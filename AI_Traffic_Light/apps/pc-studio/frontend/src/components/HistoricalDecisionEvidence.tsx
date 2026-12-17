import type { SignalDecisionEvent, TrafficHistoryPoint } from "../types";
import { matchingDecisionSample } from "../lib/analyticsHistory";
export type HistoricalDecisionTarget={event:SignalDecisionEvent;sample:TrafficHistoryPoint|null};
const display=(value:unknown)=>typeof value==="string"&&value?value:typeof value==="number"&&Number.isFinite(value)?String(value):"Unavailable";
export function HistoricalDecisionEvidence({target,onClose}:{target:HistoricalDecisionTarget;onClose:()=>void}) {
  const event=target.event;
  const sample=target.sample?matchingDecisionSample(event,[target.sample]):null;
  const details=event.details;
  return <section className="panel page-stack" aria-label="Exact historical decision record"><h2>Exact historical decision record</h2>
    <p>Retained event snapshot opened from Analytics. Current live observations below are separate and never replace this record. An exact frame match establishes recorded context, not causal execution.</p>
    <dl className="mesh-description"><dt>Event ID</dt><dd>{display(event.event_id)}</dd><dt>Recorded time</dt><dd>{new Date(event.timestamp_ms).toLocaleString()}</dd><dt>Event type</dt><dd>{event.event_type}</dd>
      <dt>Source</dt><dd>{display(details.source_id)}</dd><dt>Junction</dt><dd>{display(details.intersection_id)}</dd><dt>Provenance</dt><dd>{display(details.provenance)}</dd><dt>Strategy / profile</dt><dd>{display(details.strategy)} / {display(details.signal_profile)}</dd>
      <dt>Requested service / phase</dt><dd>{display(details.request_service??details.target_phase)}</dd><dt>Recorded prototype outcome</dt><dd>{display(details.outcome)}</dd><dt>Confirmed physical execution</dt><dd>Unavailable</dd>
      <dt>Observation role</dt><dd>{display(details.observation_role)}</dd><dt>Exactly matching occupancy frame</dt><dd>{sample?`${sample.source_frame_number} · ${sample.vehicles} vehicles · ${sample.pedestrians} pedestrians`:"Unavailable; no substitute selected"}</dd></dl>
    <details><summary>Original retained event and matching sample</summary><pre>{JSON.stringify({event,sample},null,2)}</pre></details><button type="button" onClick={onClose}>Close historical inspection</button>
  </section>;
}
