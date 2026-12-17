import { useState } from "react";
import { fetchCrosswalkControllerHistory } from "../api";
import { useSerialPolling } from "../lib/useSerialPolling";
import { apiErrorMessage } from "../lib/apiClient";
import type { SignalDecisionEvent } from "../types";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { crossingVerification, currentPriorityRequest } from "../lib/crossingEvidenceState";
import type { CrosswalkSignalSummary } from "../api";

export function CrossingEvidence({ crossing, receivedAt }: { crossing: CrosswalkSignalSummary; receivedAt: number }) {
  const [history,setHistory]=useState<SignalDecisionEvent[]|null>(null);
  const [historyError,setHistoryError]=useState<string|null>(null);
  const [loadingHistory,setLoadingHistory]=useState(false);
  const {runNow:loadHistory}=useSerialPolling(async context=>{
    setLoadingHistory(true);setHistoryError(null);
    try {const response=await fetchCrosswalkControllerHistory(crossing.crosswalk_id,context.signal);
      if(!context.isCurrent())return;
      if(response.crosswalk_id!==crossing.crosswalk_id||response.prototype_only!==true||!Array.isArray(response.events))throw Error("Crossing history identity mismatch.");
      setHistory(response.events);
    }catch(reason){if(context.isCurrent()){setHistory(null);setHistoryError(apiErrorMessage(reason));}}
    finally{setLoadingHistory(false);}
  },30000,{enabled:false,restartKey:crossing.crosswalk_id});
  const fresh = useObservationFreshness(receivedAt, 0);
  const elapsed = Date.now()-receivedAt;
  const active = fresh && crossing.status!=="unavailable";
  const evidence = crossingVerification(active?crossing.emergency_verification:null,elapsed);
  useObservationFreshness(receivedAt, 0, evidence.nextExpiry); // independent source expiry
  const remaining = crossing.emergency_priority_remaining_ms;
  useObservationFreshness(receivedAt,0,typeof remaining==="number"&&Number.isFinite(remaining)?Math.max(0,Math.min(remaining,5000)):0);
  const request=active && currentPriorityRequest(remaining,elapsed) && crossing.emergency_priority?.source_crosswalk_id ? crossing.emergency_priority : null;
  const reportedActive=active?crossing.signal?.emergency_priority_active:undefined;
  const reportedSource=active?crossing.signal?.emergency_priority_source:undefined;
  return <div className="panel page-stack"><h3>{crossing.crosswalk_id}</h3>
    <dl className="mesh-description">
      <dt>Controller scope</dt><dd>{fresh ? crossing.status : "Unavailable"}</dd>
      <dt>Camera coverage (reported)</dt><dd>{active ? crossing.camera_coverage ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Emergency evidence</dt><dd>{evidence.state==="unavailable"?"Not currently confirmed / unavailable":evidence.state}</dd>
      <dt>Verification model</dt><dd>{evidence.model ?? "Unavailable"}</dd>
      <dt>Virtual priority request</dt><dd>{request ? "Requested from " + request.source_crosswalk_id : "No current verified request displayed"}</dd>
      <dt>Request reason (recorded)</dt><dd>{request?.reason ?? "Unavailable"}</dd>
      <dt>Remaining verified request bound</dt><dd>{request && typeof remaining==="number" ? Math.max(0,Math.min(remaining,5000)-elapsed).toFixed(0)+" ms (display bound)" : "Unavailable"}</dd>
      <dt>Controller priority flag (snapshot)</dt><dd>{reportedActive===true?"Reported active":reportedActive===false?"Reported inactive":"Unavailable"}</dd>
      <dt>Controller priority source (snapshot)</dt><dd>{reportedSource ?? "Unavailable"}</dd>
      <dt>Coordination</dt><dd>{active ? crossing.coordination_status ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Reason</dt><dd>{active ? crossing.coordination_reason : "Unavailable"}</dd>
      <dt>Coordination wait (reported)</dt><dd>{active && typeof crossing.coordination_wait_seconds==="number" && Number.isFinite(crossing.coordination_wait_seconds) && crossing.coordination_wait_seconds>=0 ? crossing.coordination_wait_seconds+" s" : "Unavailable"}</dd>
      <dt>Prototype phase</dt><dd>{active ? crossing.signal?.phase ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Bound signal profile</dt><dd>{crossing.profile_binding?.signal_profile ?? "Shared active profile"} · {active ? crossing.profile_binding?.effective_profile ?? "Unavailable" : "Unavailable"} (virtual runtime only)</dd>
      <dt>Observed physical execution</dt><dd>Unavailable</dd>
    </dl>
    {evidence.sources.map(source => <p key={source.source_id}>{source.source_id}: {source.distinct_positive_frames} distinct positive frames · {source.span_ms} ms span · {source.qualifies?"Meets recorded threshold":"Candidate only"}</p>)}
    <details><summary>Recorded virtual request lifecycle</summary><p className="small-note">At most 256 coordinator events in this process; requests and acknowledgements are software facts. The controller archives these events separately. No physical service or complete history is inferred.</p>
      {crossing.emergency_lifecycle?.length ? <ol>{crossing.emergency_lifecycle.map(event=><li key={event.event_id}><strong>{event.state}</strong> · {new Date(event.timestamp_ms).toLocaleString()} · {event.source_crosswalk_id} → {event.target_crosswalk_id}<p>{event.reason}</p><code>{event.request_id ?? "Request identity unavailable"}</code></li>)}</ol> : <p>No lifecycle events returned.</p>}
    </details>
    <button type="button" disabled={loadingHistory} onClick={()=>void loadHistory()}>Read archived crossing events</button>
    {historyError&&<p role="alert" className="error-message">{historyError}</p>}
    {history&&<details><summary>Retained crossing controller events ({history.length}, query cap 100)</summary><p className="small-note">Recorded history across retained sessions; not current verification. Missing older events or physical outcomes are not reconstructed.</p>{history.map((event,index)=><article key={event.event_id??index}><strong>{event.event_type}</strong> · {new Date(event.timestamp_ms).toLocaleString()}<pre>{JSON.stringify(event.details,null,2)}</pre></article>)}</details>}
    <p className="small-note">Confirmation requires two distinct positive frames from one source at least one second apart. It is class evidence, not verified vehicle identity. A valid virtual request and a reported controller flag are separate; neither confirms causal application or physical execution. Physical actuation is disabled.</p>
  </div>;
}
