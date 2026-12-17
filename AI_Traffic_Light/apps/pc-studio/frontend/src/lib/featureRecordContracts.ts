export type FeatureRecordEvidence = {
  description:string; classification:string; identity:string;
  record:Record<string, unknown>;
};
type EvidenceSpec = { endpoint:string; classify:(value:Record<string,unknown>)=>FeatureRecordEvidence };
const object = (value:unknown):Record<string,unknown> => {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw Error("Producer returned an invalid evidence object.");
  return value as Record<string,unknown>;
};
const rows = (value:unknown):Record<string,unknown>[] => {
  if (!Array.isArray(value)) throw Error("Producer record collection unavailable.");
  return value.map(object);
};
const requireValue = (condition:unknown, message:string) => { if (!condition) throw Error(message); };
const count = (value:unknown):value is number => typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
const text = (value:unknown):value is string => typeof value === "string" && value.length > 0;
function record(description:string, classification:string, identity:string, value:Record<string,unknown>):FeatureRecordEvidence {
  return {description,classification,identity,record:value};
}
const configuration = "Recorded configuration; editing, persistence after restart and physical operation not verified";
const retained = "Retained prototype records; not physical accuracy, continuous coverage or successful mutation";
const specs: Record<string,EvidenceSpec> = {};
function register(ids:string[], endpoint:string, classify:EvidenceSpec["classify"]) {
  for (const id of ids) specs[id] = {endpoint,classify};
}
register(["inference.visibility"], "/api/settings/runtime", value => {
  requireValue(typeof value.default_confidence === "number" && value.default_confidence >= .01 && value.default_confidence <= 1, "Inference confidence unavailable.");
  return record("Applied confidence setting returned; overlay switches are local display state", configuration, "Confidence " + value.default_confidence, value);
});
register(["zones.edit","zones.live_overlay"], "/api/zones/active", value => {
  const zones = rows(value.zones);
  requireValue(zones.every(z=>text(z.id) && text(z.type) && Array.isArray(z.polygon)), "Region identity or geometry unavailable.");
  requireValue(new Set(zones.map(z=>z.id)).size === zones.length, "Ambiguous region identities.");
  return record("Canonical region configuration available; projection requires a matching image plane", configuration, zones.map(z=>z.id).join(" · ") || "No configured regions", value);
});
register(["traffic.crosswalk_regions","traffic.crosswalk_configuration","traffic.crosswalk_network"], "/api/crosswalks", value => {
  requireValue(value.schema_version===1, "Unsupported crossing schema.");
  const crossings=rows(value.crosswalks);
  requireValue(crossings.every(c=>text(c.id) && Array.isArray(c.regions)) && new Set(crossings.map(c=>c.id)).size===crossings.length, "Crossing identities or region configuration unavailable.");
  return record("Stored crossings and side-specific region configuration returned; no live exchange established", configuration, crossings.map(c=>c.id).join(" · ") || "No saved crossings", value);
});
register(["traffic.signal_timing","traffic.adaptive_rules"], "/api/traffic/signal-rules", value => {
  const profile=object(object(value.profiles)[String(value.active_profile)]);
  requireValue(value.schema_version===1 && ["fixed","adaptive","test"].includes(String(value.mode)), "Policy configuration unavailable.");
  const phases=object(profile.phases);
  requireValue(Object.values(phases).length>0 && Object.values(phases).every(p=> {
    const phase=object(p); return typeof phase.min_seconds==="number" && typeof phase.max_seconds==="number" && phase.min_seconds<=phase.max_seconds;
  }), "Protected timing bounds unavailable.");
  return record("Protected policy configuration returned; configured scenarios are not execution evidence", configuration, String(value.active_profile)+" · "+String(value.mode), value);
});
register(["traffic.rule_test"], "/api/traffic/signal-status", value => {
  requireValue(text(value.active_profile) && typeof value.data_fresh==="boolean" && typeof value.dry_run==="boolean", "Arbitration status unavailable.");
  return record("Reported prototype arbitration snapshot; no test initiated", "Prototype controller report; request acceptance and physical execution not established", String(value.active_profile)+" · "+String(value.phase_key), value);
});
register(["traffic.history","traffic.chart","traffic.export_csv","traffic.clear_history","traffic.summary"], "/api/traffic/history?minutes=0&limit=20", value => {
  const points=rows(value.points);
  requireValue(count(value.stored_samples) && count(value.max_samples) && points.every(p=>typeof p.recorded_at_ms==="number"), "Occupancy storage contract unavailable.");
  return record("Bounded occupancy history available; zero records is an empty dataset", retained, points.length+" returned / "+value.stored_samples+" retained; global cap "+value.max_samples, value);
});
register(["traffic.counting_lines","traffic.region_events","traffic.flow_history"], "/api/traffic/flow?minutes=0&limit=20", value => {
  const events=rows(value.events);
  requireValue(count(value.stored_events) && count(value.max_events) && events.every(e=>text(e.event_id)), "Tracked event storage contract unavailable.");
  return record("Bounded track-event history available; passages and region visits remain distinct", retained, events.length+" returned / "+value.stored_events+" retained; global cap "+value.max_events, value);
});
register(["dataset.capture"], "/api/dataset/status", value => {
  requireValue(typeof value.capture_enabled==="boolean" && count(value.frame_count) && count(value.metadata_count), "Capture status unavailable.");
  requireValue(value.capture_enabled===true, "Dataset capture disabled.");
  return record("Dataset capture enabled; source freshness and consent checked at capture time", "Capture preconditions only; no image saved by this check", String(value.active_dataset_id)+" · "+value.frame_count+" saved frames", value);
});
register(["dataset.review","dataset.delete"], "/api/dataset/captures?limit=20", value => {
  const captures=rows(value.captures);
  requireValue(count(value.total) && captures.every(c=>text(c.capture_id) && text(c.source_id)), "Capture identity or source metadata unavailable.");
  requireValue(new Set(captures.map(c=>c.capture_id)).size===captures.length, "Ambiguous capture IDs.");
  return record("Saved capture metadata available; no labels changed or images deleted", "Recorded dataset metadata; not training or validation results", captures.map(c=>c.capture_id).join(" · ") || "No saved captures", value);
});
register(["dataset.yolo_build"], "/api/dataset/training-dataset/status", value => {
  requireValue(typeof value.ready==="boolean" && typeof value.stale==="boolean" && count(value.eligible_frame_count) && count(value.train_count) && count(value.val_count), "Managed dataset contract unavailable.");
  return record(value.ready===true && value.stale===false ? "Current managed dataset reported ready" : "Managed dataset needs an explicit build or review", "Managed dataset status; no build or training initiated", String(value.dataset_yaml)+" · "+value.train_count+" train / "+value.val_count+" validation", value);
});
for(const feature of ["training.run","training.convergence","training.early_stop","model.export"]) {
  register([feature], "/api/training/status", value => {
    requireValue(typeof value.training_available==="boolean" && text(value.status), "Training service contract unavailable.");
    let description:string;
    if(feature==="training.run") {
      requireValue(value.training_available===true,"Training dependency unavailable.");
      description=value.status==="running"?"Training producer reports an active run; another run cannot start":"Training dependency available; dataset and configuration are validated separately before start";
    }else if(feature==="training.convergence") {
      const history=rows(value.history);
      requireValue(text(value.active_run_id)&&history.length>0&&history.every(point=>count(point.epoch)&&typeof point.fitness==="number"&&Number.isFinite(point.fitness)),"No run-attributed convergence measurements returned.");
      description="Run-attributed convergence history returned; "+history.length+" recorded epochs";
    }else if(feature==="training.early_stop") {
      const early=object(value.early_stopping);
      requireValue(text(value.active_run_id)&&early.enabled===true&&count(early.patience)&&early.patience>=1&&count(early.epochs_without_improvement),"No run-attributed early-stop state returned.");
      description=early.stopped_early===true?"Producer reports early stop for this training run":"Early-stop state reported; no stop outcome inferred";
    }else {
      requireValue(text(value.active_run_id)&&["completed","early_stopped"].includes(String(value.status))&&text(value.best_model_path),"Export requires a completed run with a reported checkpoint.");
      description="Reported completed-run checkpoint meets export preconditions; package integrity is checked only during explicit export";
    }
    return record(description, "Training producer report; not independently verified model accuracy or deployment", text(value.active_run_id)?value.active_run_id:"No recorded run", value);
  });
}
register(["logs.inspect"], "/api/logs/recent?limit=100", value => {
  const logs=rows(value.logs);
  requireValue(logs.every(l=>text(l.timestamp) && text(l.level) && text(l.message)), "Log records unavailable.");
  return record("Bounded backend logs returned", "Recorded service diagnostics; not measured uptime", logs.length+" recent records; request IDs retained where supplied", value);
});
export function recordEvidenceFeature(feature:string):boolean { return Object.prototype.hasOwnProperty.call(specs,feature); }
export function featureRecordEndpoint(feature:string):string|null { return specs[feature]?.endpoint??null; }
export function qualifyFeatureRecord(feature:string,value:unknown):FeatureRecordEvidence {
  const spec=specs[feature];if(!spec)throw Error("No feature-specific producer contract.");
  return spec.classify(object(value));
}
