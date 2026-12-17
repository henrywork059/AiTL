import "./trackingPresentation.css";
import { useEffect, useRef, useState } from "react";
import type { ExperimentalTracking } from "../types/experimentalTracking";
import { trackingNumber, validTrail, qualifiedAssociationPairs } from "../lib/trackingPreviewState";

export type TrackingVisibility = { trails: boolean; predictions: boolean; id: boolean; className: boolean; speed: boolean; waiting: boolean };

export function TrackingOverlay({ data, visibility }: { data: ExperimentalTracking; visibility: TrackingVisibility }) {
  const o = data.observation!;
  const element = useRef<SVGSVGElement>(null);
  const [width, setWidth] = useState(o.width);
  useEffect(() => {
    const observer = new ResizeObserver(entries => setWidth(Math.max(1, entries[0].contentRect.width)));
    if (element.current) observer.observe(element.current);
    return () => observer.disconnect();
  }, []);
  const labelSize = 12 * o.width / width;
  return <svg ref={element} className="tracking-image-overlay" viewBox={`0 0 ${o.width} ${o.height}`} preserveAspectRatio="xMidYMid meet" aria-label="Experimental observed trails and dashed predicted paths">
    {data.tracks.filter(t => t.state === "observed" || t.state === "predicted").map(track => {
      const motion = data.analytics?.tracks.find(item => item.track_id === track.track_id);
      const trail = validTrail(motion?.trail_px, o.width, o.height);
      const prediction = motion?.prediction_px;
      const predicted = prediction?.state === "predicted" && prediction.expires_at_ms >= Date.now() ? validTrail(prediction.points, o.width, o.height) : [];
      const text = [visibility.id ? track.track_id : "", visibility.className ? track.label : "", track.state,
        visibility.speed ? trackingNumber(motion?.speed_kmh, "km/h") : "", visibility.waiting ? trackingNumber(motion?.waiting_seconds, "s wait") : ""].filter(Boolean).join(" · ");
      return <g key={track.track_id} data-track-state={track.state}>
        {visibility.trails && trail.length > 1 && <polyline data-observed-trail points={trail.map(p => p.join(",")).join(" ")} fill="none" stroke="var(--color-chart-vehicle)" strokeWidth="3" />}
        {visibility.predictions && predicted.length > 1 && <polyline data-predicted-path points={predicted.map(p => p.join(",")).join(" ")} fill="none" stroke="var(--color-primary)" strokeWidth="3" strokeDasharray="8 6" />}
        {text && <text x={track.box[0]} y={Math.max(labelSize, track.box[1] - 8)} style={{fontSize:labelSize}} className="tracking-image-label">{text}</text>}
      </g>;
    })}
  </svg>;
}

export function TrackingDetails({ data, available, junctionId }: { data: ExperimentalTracking | null | undefined; available: ExperimentalTracking | null; junctionId?: string }) {
  const analytics = available?.analytics;
  const queue = analytics?.queue;
  const pairs = qualifiedAssociationPairs(available,junctionId);
  return <section className="panel experimental-tracking-panel" aria-label="Experimental tracking analytics">
    <div className="panel-header"><h2>Experimental tracking</h2><span className="status-pill">{!data?.enabled ? "Disabled" : available ? "Current" : "Unavailable"}</span></div>
    <p className="small-note">Camera-local observations; no signal authority. Speeds require explicit valid calibration. Solid trails are observed; dashed paths are predictions.</p>
    {data?.error && <p role="status" className="small-note">{data.error}</p>}
    {analytics?.reason && <p className="small-note">{analytics.reason}</p>}
    <div className="table-wrapper" role="region" aria-label="Experimental track measurements" tabIndex={0}><table>
      <thead><tr><th>Track / class</th><th>State</th><th>Speed</th><th>Speed uncertainty</th><th>Waiting</th><th>Behavior</th></tr></thead>
      <tbody>{available?.tracks.map(track => { const motion = analytics?.tracks.find(item => item.track_id === track.track_id); return <tr key={track.track_id}><td>{track.track_id} / {track.label}</td><td>{track.state}</td><td>{trackingNumber(motion?.speed_kmh, "km/h")}</td><td>{trackingNumber(motion?.speed_uncertainty_kmh, "km/h")}</td><td>{trackingNumber(motion?.waiting_seconds, "s")}</td><td>{motion?.behavior ?? "unknown"}</td></tr>; })}</tbody>
    </table></div>
    {!available?.tracks.length && <p className="small-note">{available ? "No current tracks." : "No qualified current tracking observation."}</p>}
    <div className="workspace-device-facts"><div><span>Queue count / length</span><strong>{queue && (queue.state === "estimated" || queue.state === "partial") ? `${queue.count_is_lower_bound===true || queue.state==="partial" ? "At least " : ""}${queue.count ?? "Unavailable"} / ${trackingNumber(queue.length_m, "m")}` : "Unavailable"}</strong></div><div><span>Same-junction association</span><strong>{analytics?.associations.state ?? "Unavailable"}</strong></div><div><span>Conflict advisory</span><strong>{analytics?.conflicts.state ?? "Unavailable"}</strong></div></div>
    <dl className="mesh-description"><dt>Calibration version</dt><dd>{analytics?.calibration_version ?? "Unavailable"}</dd><dt>Observed ground-contact span (not vehicle extent)</dt><dd>{queue && (queue.state==="estimated" || queue.state==="partial") ? trackingNumber(queue.observed_contact_span_m,"m") : "Unavailable"}</dd><dt>Observed queued-track departures</dt><dd>{queue?.discharge_basis==="observed_queued_track_region_departure" ? queue.discharge_count ?? "Unavailable" : "Unavailable"}</dd></dl>
    <h3>Same-junction association evidence</h3>
    {pairs.length ? <div className="table-wrapper"><table><thead><tr><th>Track</th><th>Other source / track</th><th>Junction</th><th>Distance</th><th>Uncertainty</th></tr></thead><tbody>{pairs.map((pair,i)=><tr key={i}><td>{pair.trackId}</td><td>{pair.otherSource} / {pair.otherTrack}</td><td>{pair.junction}</td><td>{trackingNumber(pair.distance,"m")}</td><td>{trackingNumber(pair.uncertainty,"m")}</td></tr>)}</tbody></table></div> : <p>No qualified association pairs available.</p>}
    <p className="small-note">Association is geometry/time-gated, not persistent identity or a probability score. Partial queue counts are lower bounds; contact span is not physical queue length. No signal authority.</p>
  </section>;
}
