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
