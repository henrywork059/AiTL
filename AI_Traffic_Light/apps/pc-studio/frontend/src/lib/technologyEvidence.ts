/** Exact navigation must never silently select another retained run. */
export function selectEvidenceEntry<T extends {id:string;kind:string}>(entries:T[], selected:string, pinned:boolean):T|undefined {
  if (!selected) return pinned?undefined:entries[0];
  const matches=entries.filter(e=>e.kind+":"+e.id===selected);
  return matches.length===1?matches[0]:pinned?undefined:entries[0];
}

export function singleExperimentFeature(feature:string):boolean {
  return ["traffic.experiment_compare","traffic.experiment_metrics","traffic.experiment_history"].includes(feature);
}

export function verifiedSingleRun(run:unknown,id:string):boolean {
  if (!run || typeof run!=="object" || !id) return false;
  const v=run as Record<string,unknown>;
  const scenario=v.scenario as Record<string,unknown>|null;
  const fixed=v.fixed as Record<string,unknown>|null;
  const adaptive=v.adaptive as Record<string,unknown>|null;
  return v.run_id===id && v.prototype_only===true && !!scenario &&
    typeof scenario.seed==="number" && Number.isSafeInteger(scenario.seed) &&
    typeof scenario.duration_seconds==="number" && Number.isFinite(scenario.duration_seconds) && scenario.duration_seconds>0 &&
    Array.isArray(scenario.comparison) && scenario.comparison.join(",")==="fixed,adaptive" &&
    !!fixed && fixed.mode==="fixed" && !!fixed.metrics && !!adaptive && adaptive.mode==="adaptive" && !!adaptive.metrics &&
    !!v.comparison && typeof v.comparison==="object" && !Array.isArray(v.comparison);
}

export function cameraEvidenceFeature(feature:string):boolean {
  return ["camera.receive_frame","camera.preview_stream","camera.simulation","camera.simulation_density","camera.simulation_pause"].includes(feature);
}
/** Receiver status is evidence of a retained frame, not network uptime or successful UI rendering. */
export function qualifiedCameraEvidence(value:unknown,feature:string,source:string|null,elapsed:number) {
  if(!value||typeof value!=="object"||!cameraEvidenceFeature(feature)||!Number.isFinite(elapsed)||elapsed<0)return null;
  const c=value as Record<string,unknown>;
  if(c.frame_available!==true||c.stale!==false||typeof c.active_source_id!=="string"||!c.active_source_id||
    (source!==null&&c.active_source_id!==source)||typeof c.age_ms!=="number"||!Number.isFinite(c.age_ms)||c.age_ms<0||c.age_ms+elapsed>5000||
    typeof c.received_at_ms!=="number"||!Number.isFinite(c.received_at_ms)||typeof c.frame_number!=="number"||!Number.isSafeInteger(c.frame_number)||c.frame_number<0)return null;
  const simulation=c.mode==="simulation"&&c.simulation_enabled===true&&c.origin==="simulation";
  const receiver=c.mode==="receiver"&&c.simulation_enabled===false&&c.origin==="upload";
  if(!simulation&&!receiver)return null;
  if(feature==="camera.receive_frame"&&!receiver)return null;
  if(feature.startsWith("camera.simulation")&&!simulation)return null;
  if(feature==="camera.simulation_density"&&!["light","normal","busy"].includes(String(c.simulation_density)))return null;
  if(feature==="camera.simulation_pause"&&typeof c.simulation_paused!=="boolean")return null;
  const description=feature==="camera.receive_frame"?"Current receiver frame recorded":
    feature==="camera.preview_stream"?"Current preview source frame recorded; rendering not verified":
    feature==="camera.simulation_density"?"Reported simulation density: "+c.simulation_density:
    feature==="camera.simulation_pause"?"Reported simulation state: "+(c.simulation_paused?"paused":"running"):"Current synthetic camera frame recorded";
  return {age:c.age_ms,description,classification:simulation?"Synthetic simulation observation":"Receiver frame observation — not field validation",
    identity:c.active_source_id+" · frame "+c.frame_number+" · received "+c.received_at_ms};
}

const nonempty=(v:unknown):v is string=>typeof v==="string"&&v.trim().length>0;
const obj=(v:unknown):Record<string,unknown>=>v&&typeof v==="object"&&!Array.isArray(v)?v as Record<string,unknown>:{};
const finite=(v:unknown):v is number=>typeof v==="number"&&Number.isFinite(v);
export function configurationEvidenceFeature(feature:string):boolean {
  return ["inference.load_model","inference.manage_models","settings.runtime","traffic.junction_network","traffic.junction_camera_assignment","traffic.junction_crosswalk_edges"].includes(feature);
}
/** Registry/status agreement is a snapshot, not accuracy or successful mutation. */
export function qualifiedModelEvidence(feature:string,registry:unknown,status?:unknown) {
  const r=obj(registry), m=obj(status);
  if(!Array.isArray(r.models)||r.total!==r.models.length)return null;
  const rows=r.models.map(obj);
  if(rows.some(v=>!nonempty(v.model_id)||!finite(v.size_bytes)||v.size_bytes<=0)||new Set(rows.map(v=>v.model_id)).size!==rows.length)return null;
  const active=rows.filter(v=>v.is_active===true), defaults=rows.filter(v=>v.is_default===true);
  if((r.active_model_id===null?active.length!==0:active.length!==1||active[0].model_id!==r.active_model_id)||
     (r.default_model_id===null?defaults.length!==0:defaults.length!==1||defaults[0].model_id!==r.default_model_id))return null;
  if(feature==="inference.manage_models")return {description:"Model registry available: "+rows.length+" checkpoint(s)",identity:"Active: "+(r.active_model_id??"none")+" · default: "+(r.default_model_id??"none"),classification:"Recorded model registry configuration; management actions not tested"};
  if(feature!=="inference.load_model"||m.backend_available!==true||m.model_loaded!==true||!nonempty(m.active_model_id)||m.active_model_id!==r.active_model_id||!finite(m.loaded_at_ms)||m.loaded_at_ms<0||m.error!==null)return null;
  return {description:"Matching loaded model reported",identity:m.active_model_id+" · loaded "+m.loaded_at_ms,classification:"Reported inference runtime state; detection accuracy not established"};
}
export function qualifiedRuntimeConfiguration(value:unknown) {
  const v=obj(value);
  if(!finite(v.default_confidence)||v.default_confidence<0||v.default_confidence>1||
    !finite(v.live_poll_interval_ms)||v.live_poll_interval_ms<=0||!finite(v.inference_interval_ms)||v.inference_interval_ms<=0||
    !finite(v.training_patience)||!Number.isSafeInteger(v.training_patience)||v.training_patience<0||
    !["DEBUG","INFO","WARNING","ERROR"].includes(String(v.log_level)))return null;
  return {description:"Applied runtime settings returned",identity:"Confidence "+v.default_confidence+" · live poll "+v.live_poll_interval_ms+" ms · inference "+v.inference_interval_ms+" ms · patience "+v.training_patience+" · "+v.log_level,classification:"Reported configuration snapshot; persistence after restart not established"};
}
export function qualifiedJunctionConfiguration(feature:string,value:unknown,id:string,preferred:string|null) {
  const n=obj(value);
  if(n.schema_version!==1||!Array.isArray(n.intersections)||!Array.isArray(n.links)||!nonempty(id))return null;
  const nodes=n.intersections.map(obj);
  if(nodes.some(v=>!nonempty(v.id))||new Set(nodes.map(v=>v.id)).size!==nodes.length)return null;
  const junction=nodes.find(v=>v.id===id);
  if(!junction||!Array.isArray(junction.source_ids)||!junction.source_ids.every(nonempty)||new Set(junction.source_ids).size!==junction.source_ids.length||
     (junction.primary_source_id!==null&&(!nonempty(junction.primary_source_id)||!junction.source_ids.includes(junction.primary_source_id)))||(preferred!==null&&!junction.source_ids.includes(preferred)))return null;
  const sources=junction.source_ids as string[];
  const links=n.links.map(obj);
  if(links.some(l=>!nonempty(l.id)||!nodes.some(v=>v.id===l.source_intersection_id)||!nodes.some(v=>v.id===l.destination_intersection_id)||typeof l.enabled!=="boolean"||!finite(l.travel_time_seconds)||l.travel_time_seconds<0)||new Set(links.map(l=>l.id)).size!==links.length)return null;
  const edges=obj(junction.crosswalk_edges);
  const edgeKeys=["north","east","south","west"];
  if(!edgeKeys.every(k=>edges[k]===null||nonempty(edges[k])))return null;
  const assigned=edgeKeys.flatMap(k=>nonempty(edges[k])?[k+": "+edges[k]]:[]);
  let description:string, identity:string;
  if(feature==="traffic.junction_network"){description="Stored junction topology returned";identity=id+" · "+links.filter(l=>l.source_intersection_id===id||l.destination_intersection_id===id).length+" configured link(s)";}
  else if(feature==="traffic.junction_camera_assignment"){description="Stored camera assignments returned";identity=id+" · "+(sources.join(", ")||"no assigned cameras")+" · primary "+(junction.primary_source_id??"none");}
  else if(feature==="traffic.junction_crosswalk_edges"){description="Stored crossing edge assignments returned";identity=id+" · "+(assigned.join(" · ")||"no assigned crossings");}
  else return null;
  return {description,identity,classification:"Stored configuration snapshot; no live connection or physical operation established",selection:{id,sourceIds:sources,preferredSourceId:preferred??(nonempty(junction.primary_source_id)?junction.primary_source_id:sources[0]??null)}};
}
