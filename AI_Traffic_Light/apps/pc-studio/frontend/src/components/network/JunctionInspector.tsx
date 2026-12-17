import type { JunctionOverviewNode, JunctionLink } from "../../types/junctionNetwork";

export function JunctionInspector({ node, current, statusAvailable, links, onVision, onConfigure, onAnalytics }: {
  node: JunctionOverviewNode | undefined; current: boolean; statusAvailable: boolean; links: JunctionLink[];
  onVision: () => void; onConfigure: () => void; onAnalytics: () => void;
}) {
  if (!node) return <aside className="panel mesh-inspector"><h2>Junction inspection</h2><p>Select a junction on the map.</p></aside>;
  const live = node.live;
  const related = links.filter(link => link.source_intersection_id === node.id || link.destination_intersection_id === node.id);
  return <aside className="panel mesh-inspector">
    <div className="panel-header"><div><h2>{node.label}</h2><p className="small-note"><code>{node.id}</code></p></div></div>
    <p className="status-pill muted">{current ? live.observation_provenance.replaceAll("_", " ") : "Observation unavailable"}</p>
    <dl className="mesh-facts">
      <div><dt>Source</dt><dd>{current ? live.source_id : "Unavailable"}</dd></div>
      <div><dt>Prototype phase</dt><dd>{current ? live.phase?.replaceAll("_", " ") ?? "Unavailable" : "Unavailable"}</dd></div>
      <div><dt>Vehicle demand</dt><dd>{current ? `${live.vehicle.total} observed · ${live.vehicle.waiting} waiting` : "Unavailable"}</dd></div>
      <div><dt>Pedestrian demand</dt><dd>{current ? `${live.pedestrian.total} observed · ${live.pedestrian.waiting} waiting · ${live.pedestrian.crossing} crossing` : "Unavailable"}</dd></div>
      <div><dt>Decision</dt><dd>{current ? live.decision?.replaceAll("_", " ") ?? "Unavailable" : "Unavailable"}</dd></div>
    </dl>
    {current && live.decision_reason && <p className="mesh-decision-reason">{live.decision_reason}</p>}
    <p className="small-note">Phase is a prototype controller display. Physical signal feedback is unavailable.</p>
    <h3>Assigned sources</h3>
    {node.cameras.length ? <ul className="mesh-source-list">{node.cameras.map(camera => <li key={camera.source_id}>
      <strong>{camera.source_id}</strong><span>{camera.kind.replaceAll("_", " ")} · {statusAvailable ? camera.state : "Status unavailable"}</span>
    </li>)}</ul> : <p className="small-note">No sources assigned.</p>}
    <h3>Logical links</h3>
    <p className="small-note">{related.length ? related.map(link => `${link.source_intersection_id} → ${link.destination_intersection_id}${link.enabled ? "" : " (disabled)"}`).join(" · ") : "No configured links."} Configured links do not establish live cooperation.</p>
    {statusAvailable && node.warnings.map(warning => <p key={warning.code + (warning.source_id ?? "")} className="warning-box">{warning.message}</p>)}
    <div className="button-row wrap-row">
      <button type="button" onClick={onVision} disabled={!node.source_ids.length}>Vision</button>
      <button type="button" onClick={onAnalytics}>Analytics</button>
      <button type="button" onClick={onConfigure}>Configure</button>
    </div>
  </aside>;
}
