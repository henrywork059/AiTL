import { useObservationFreshness } from "../lib/useObservationFreshness";
import { crossingVerification, currentPriorityRequest } from "../lib/crossingEvidenceState";
import type { CrosswalkSignalSummary } from "../api";

export function CrossingEvidence({ crossing, receivedAt }: { crossing: CrosswalkSignalSummary; receivedAt: number }) {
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
      <dt>Observed physical execution</dt><dd>Unavailable</dd>
    </dl>
    {evidence.sources.map(source => <p key={source.source_id}>{source.source_id}: {source.distinct_positive_frames} distinct positive frames · {source.span_ms} ms span · {source.qualifies?"Meets recorded threshold":"Candidate only"}</p>)}
    <p className="small-note">Confirmation requires two distinct positive frames from one source at least one second apart. It is class evidence, not verified vehicle identity. A valid virtual request and a reported controller flag are separate; neither confirms causal application or physical execution. Physical actuation is disabled.</p>
  </div>;
}
