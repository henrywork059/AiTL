import type { FeatureSnapshot } from "../lib/featureSnapshot";
import { recordEvidenceFeature, readFeatureRecordEvidence } from "../lib/featureRecordEvidence";
import { apiErrorMessage } from "../lib/apiClient";
import { useState } from "react";
import { fetchCameraInference, fetchInferenceStatusStrict, fetchCameraStatusStrict, fetchModelRegistryStrict, fetchRuntimeSettingsStrict, fetchTrafficStateStrict } from "../api";
import { fetchSimulationExperiment, fetchSimulationExperiments } from "../experimentApi";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { currentNetworkObservation, qualifiedDecisionContext } from "../lib/networkObservation";
import { validDetectionFrame } from "../lib/engineeringEvidence";
import { currentTracking } from "../lib/trackingPreviewState";
import { chooseInspectionSource, inspectionSelection, type InspectionSelection } from "../lib/inspectionSelection";
import { useSerialPolling } from "../lib/useSerialPolling";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { singleExperimentFeature, verifiedSingleRun, cameraEvidenceFeature, qualifiedCameraEvidence, configurationEvidenceFeature, qualifiedModelEvidence, qualifiedRuntimeConfiguration, qualifiedJunctionConfiguration } from "../lib/technologyEvidence";

type RuntimeCheck = { started:number; age:number; description:string; classification:string; identity:string; selection?:InspectionSelection; runId?:string; record?:Record<string,unknown> };
const liveFeatures=["inference.run_frame","inference.track_objects","traffic.decide","traffic.live_signal","traffic.junction_observability","zones.count","traffic.regions"];

/** Explicit read-only checks. A configured capability does not establish current evidence. */
export function FeatureEvidence({feature,inspection,onInspection,onExactRun,onRecord,onSnapshot}:{onSnapshot?:(snapshot:FeatureSnapshot)=>void;onRecord?:(kind:"model"|"capture",id:string)=>void;feature:string;inspection?:InspectionSelection|null;onInspection?:(value:InspectionSelection)=>void;onExactRun?:(runId:string)=>void}) {
  const [check,setCheck]=useState<RuntimeCheck|null>(null);
  const [checking,setChecking]=useState(false);
  const [failure,setFailure]=useState<string|null>(null);
  const eligible=liveFeatures.includes(feature)||singleExperimentFeature(feature)||cameraEvidenceFeature(feature)||configurationEvidenceFeature(feature)||recordEvidenceFeature(feature);
  const {runNow}=useSerialPolling(async context=>{
    const started=Date.now();
    setChecking(true);setCheck(null);setFailure(null);
    try {
      let value:RuntimeCheck;
      if(recordEvidenceFeature(feature)){
        value={started,age:0,...await readFeatureRecordEvidence(feature,context.signal)};
      }else if(singleExperimentFeature(feature)){
        const list=await fetchSimulationExperiments(50,context.signal);
        if(list.prototype_only!==true || !Array.isArray(list.experiments))throw Error("Stored prototype run listing unavailable.");
        const entries=list.experiments.filter(e=>typeof e.run_id==="string"&&e.run_id&&Number.isFinite(e.created_at_ms)).sort((a,b)=>b.created_at_ms-a.created_at_ms||a.run_id.localeCompare(b.run_id));
        const id=entries[0]?.run_id;
        if(!id||entries.filter(e=>e.run_id===id).length!==1)throw Error("No unique stored run returned.");
        const run=await fetchSimulationExperiment(id,context.signal);
        if(!verifiedSingleRun(run,id))throw Error("Stored run identity or prototype scope mismatch.");
        value={started,age:0,description:"Stored fixed/adaptive run verified",classification:"Executed simulation — stored producer record, not physical validation",identity:id,runId:id,record:run as unknown as Record<string,unknown>};
      }else if(cameraEvidenceFeature(feature)){
        const camera=await fetchCameraStatusStrict(context.signal);
        const record=qualifiedCameraEvidence(camera,feature,inspection?.preferredSourceId??null,Date.now()-started);
        if(!record)throw Error("No matching fresh camera frame or simulation state.");
        value={started,age:record.age,description:record.description,classification:record.classification,identity:record.identity,record:camera as unknown as Record<string,unknown>};
      }else if(configurationEvidenceFeature(feature)){
        if(feature==="inference.load_model"||feature==="inference.manage_models"){
          const registry=await fetchModelRegistryStrict();
          const status=feature==="inference.load_model"?await fetchInferenceStatusStrict(context.signal):null;
          const record=qualifiedModelEvidence(feature,registry,status);
          if(!record)throw Error("Model registry or loaded model evidence unavailable or inconsistent.");
          value={started,age:0,...record,record:registry as unknown as Record<string,unknown>};
        }else if(feature==="settings.runtime"){
          const settings=await fetchRuntimeSettingsStrict(context.signal);
          const record=qualifiedRuntimeConfiguration(settings);
          if(!record)throw Error("Applied runtime settings unavailable or invalid.");
          value={started,age:0,...record,record:settings as unknown as Record<string,unknown>};
        }else{
          const overview=await fetchJunctionNetworkOverview(context.signal);
          const record=qualifiedJunctionConfiguration(feature,overview.network,inspection?.id??overview.network.active_intersection_id,inspection?.preferredSourceId??null);
          if(!record)throw Error("Selected junction configuration unavailable or inconsistent.");
          value={started,age:0,...record,record:overview.network as unknown as Record<string,unknown>};
        }
      }else{
        const overview=await fetchJunctionNetworkOverview(context.signal);
        const node=overview.junctions.find(n=>n.id===(inspection?.id??overview.observation_intersection_id));
        if(!node)throw Error("Selected junction unavailable.");
        const source=chooseInspectionSource(node.source_ids,inspection?.preferredSourceId,node.primary_source_id);
        if(!source||(inspection?.preferredSourceId&&source!==inspection.preferredSourceId)||source!==node.live.source_id||!currentNetworkObservation(node,overview,Date.now()-started))throw Error("No current source-qualified junction observation.");
        const selection={...inspectionSelection(node,inspection??null),preferredSourceId:source};
        const age=overview.generated_at_ms-node.live.source_timestamp_ms!;
        const classification=node.live.observation_provenance==="simulation"?"Synthetic simulation observation":node.live.observation_provenance==="manual_test"?"Manual-test observation":"Camera-derived prototype observation — not independently validated";
        let identity=source+" · junction "+node.id+" · observed "+node.live.source_timestamp_ms;
        let description="Current junction observation available";
        let evidenceAge=age;
        let payload:Record<string,unknown>={overview};
        if(feature==="inference.run_frame"||feature==="inference.track_objects"){
          const [model,inference]=await Promise.all([fetchInferenceStatusStrict(context.signal),fetchCameraInference(source,context.signal)]);
          payload={overview,model,inference};
          const frame=inference.frame;
          const frameAge=inference.diagnostics?.frame_age_ms;
          if(!model.model_loaded||!model.active_model_id||inference.source_id!==source||inference.model_id!==model.active_model_id||
            !inference.diagnostics?.fresh||typeof frameAge!=="number"||!Number.isFinite(frameAge)||frameAge<0||!validDetectionFrame(frame,source)||
            frame.timestamp_ms!==node.live.source_timestamp_ms)throw Error("No matching current inference frame.");
          evidenceAge=Math.max(age,frameAge);
          identity+=" · frame "+frame.source_frame_number+" · model "+model.active_model_id;
          description="Current detection frame available";
          if(feature==="inference.track_objects"){
            if(!currentTracking(inference.experimental_tracking,frame,source,model.active_model_id))throw Error("No qualified current tracking record.");
            description="Current experimental tracking record available";
          }
        }else if(feature==="zones.count"||feature==="traffic.regions"){
          const state=await fetchTrafficStateStrict(context.signal);
          const observation=state.traffic_observation;
          const recorded=node.live.decision_context?.observation_identity as Record<string,unknown>|null|undefined;
          const generations=["session_generation","source_epoch","mode_generation"] as const;
          if(!observation || !recorded || generations.some(key=>!Object.prototype.hasOwnProperty.call(observation,key)||!Object.prototype.hasOwnProperty.call(recorded,key)||observation[key]!==recorded[key]) || observation.provenance!==recorded.provenance)throw Error("Region count observation lifetime does not match the recorded decision.");
          if(!observation?.available || observation.source_id!==source || observation.intersection_id!==node.id || observation.source_timestamp_ms!==node.live.source_timestamp_ms || !Number.isSafeInteger(state.evaluated_frame_number) || state.evaluated_frame_number!==node.live.decision_context?.source_frame_number)throw Error("Region counts have no matching current observation.");
          description="Source-qualified current region count report; not flow or unique journeys";
          identity+=" · observed region snapshot";
          value={started,age,description,classification,identity,selection,record:state as unknown as Record<string,unknown>};
          if(context.isCurrent())setCheck(value);
          return;
        }else if(feature==="traffic.decide"||feature==="traffic.live_signal"){
          const decision=qualifiedDecisionContext(node,true,source);
          if(!decision||typeof decision.decision_id!=="string"||!decision.decision_id||(feature==="traffic.live_signal"&&!node.live.phase))throw Error("No matching recorded decision identity.");
          payload={overview,decision};
          identity+=" · decision "+decision.decision_id;
          description=feature==="traffic.live_signal"?"Current reported prototype phase available":"Current attributed decision explanation available";
        }
        if(evidenceAge+Date.now()-started>5000)throw Error("Observation expired during evidence check.");
        value={started,age:evidenceAge,description,classification,identity,selection,record:payload};
      }
      if(context.isCurrent())setCheck(value);
    }catch(error){if(context.isCurrent())setFailure(apiErrorMessage(error,"Runtime evidence unavailable."));}
    finally{setChecking(false);}
  },1500,{enabled:false});
  const fresh=useObservationFreshness(check?.started??null,check?.age??null);
  const current=check&&(check.runId||fresh)?check:null;
  return <>
    <dl className="mesh-description"><dt>Runtime evidence</dt><dd>{current?.description??(eligible?"Not currently verified":"No feature-specific readiness producer linked")}</dd><dt>Observed evidence class</dt><dd>{current?.classification??"Unavailable — capability description only"}</dd><dt>Recorded identity</dt><dd>{current?.identity??"Unavailable"}</dd></dl>
    {eligible && <button type="button" disabled={checking} onClick={()=>void runNow()}>Check feature evidence</button>}
    {failure && <p role="status" className="small-note">{failure}</p>}
    {check&&!current && <p className="small-note">Live evidence expired; refresh to inspect a new observation.</p>}
    {current?.record && onRecord && (["models","captures"] as const).flatMap(kind=>{
      const records=current.record?.[kind];if(!Array.isArray(records))return [];
      const field=kind==="models"?"model_id":"capture_id";
      return records.flatMap(record=>{if(!record||typeof record!=="object"||typeof record[field]!=="string")return [];const id=record[field] as string;return [<button type="button" key={kind+":"+id} onClick={()=>onRecord(kind==="models"?"model":"capture",id)}>Inspect exact {kind==="models"?"model":"capture"} {id}</button>];});
    })}
    {current?.record && onSnapshot && <button type="button" onClick={()=>onSnapshot(structuredClone({feature,checkedAt:current.started,identity:current.identity,classification:current.classification,description:current.description,record:current.record!,selection:current.selection}))}>Open exact snapshot in Evidence</button>}
    {current?.record && <details><summary>Inspect exact returned producer snapshot</summary><p className="small-note">Read-only snapshot from this check; missing fields remain unavailable. Refresh reads a new snapshot.</p><pre>{JSON.stringify(current.record,null,2)}</pre></details>}
    {current?.runId && onExactRun && <button type="button" onClick={()=>onExactRun(current.runId!)}>Open exact stored run</button>}
    {current?.selection && onInspection && <><button type="button" onClick={()=>onInspection(current.selection!)}>Inspect qualified source</button><p className="small-note">The inspector receives the junction/source selection and may receive a newer observation or configuration; this is not an immutable live-event link.</p></>}
  </>;
}
