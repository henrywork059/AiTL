import { useObservationFreshness } from "../lib/useObservationFreshness";
import type { CrosswalkSignalSummary } from "../api";

export function CrossingEvidence({ crossing, receivedAt }: { crossing: CrosswalkSignalSummary; receivedAt: number }) {
  const fresh = useObservationFreshness(receivedAt, 0);
  const verification = crossing.emergency_verification;
  const validity = verification?.sources.length ? Math.min(...verification.sources.map(source => source.valid_for_ms)) : 0;
  const evidenceFresh = useObservationFreshness(receivedAt, 0, validity);
  const requestFresh = useObservationFreshness(receivedAt, 0, crossing.emergency_priority_remaining_ms ?? 0);
  return <div className="panel page-stack"><h3>{crossing.crosswalk_id}</h3>
    <dl className="mesh-description">
      <dt>Controller scope</dt><dd>{fresh ? crossing.status : "Unavailable"}</dd>
      <dt>Camera coverage (reported)</dt><dd>{fresh ? crossing.camera_coverage ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Emergency evidence</dt><dd>{fresh && verification && evidenceFresh && verification.sources.length ? verification.state : "Not currently confirmed / unavailable"}</dd>
      <dt>Verification model</dt><dd>{fresh && evidenceFresh ? verification?.model_id ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Virtual priority request</dt><dd>{fresh && requestFresh && crossing.emergency_priority ? "Requested from " + crossing.emergency_priority.source_crosswalk_id : "No current verified request displayed"}</dd>
      <dt>Coordination</dt><dd>{fresh ? crossing.coordination_status ?? "Unavailable" : "Unavailable"}</dd>
      <dt>Reason</dt><dd>{fresh ? crossing.coordination_reason : "Unavailable"}</dd>
      <dt>Prototype phase</dt><dd>{fresh ? crossing.signal?.phase ?? "Unavailable" : "Unavailable"}</dd>
    </dl>
    {fresh && evidenceFresh && verification?.sources.map(source => <p key={source.source_id}>{source.source_id}: {source.distinct_positive_frames} distinct positive frames · {source.span_ms} ms span</p>)}
    <p className="small-note">Confirmation requires two distinct positive frames from one source at least one second apart. It is class evidence, not verified vehicle identity. Physical actuation is disabled.</p>
  </div>;
}
