import type { FeatureSnapshot } from "../lib/featureSnapshot";
export function RecordedFeatureEvidence({snapshot,onClose}:{snapshot:FeatureSnapshot;onClose:()=>void}) {
  return <section className="panel page-stack" aria-label="Exact feature evidence snapshot"><h2>Exact feature evidence snapshot</h2>
    <dl className="mesh-description"><dt>Feature</dt><dd>{snapshot.feature}</dd><dt>Check started</dt><dd>{new Date(snapshot.checkedAt).toLocaleString()}</dd><dt>Recorded identity</dt><dd>{snapshot.identity}</dd><dt>Evidence class at check</dt><dd>{snapshot.classification}</dd><dt>Reported capability at check</dt><dd>{snapshot.description}</dd></dl>
    <p>This is the original returned producer payload copied from Technology in this browser session. It is historical inspection context, not a current verification. Configuration and availability snapshots are not operational events. Missing execution, physical confirmation or immutable event IDs remain unavailable.</p>
    <details open><summary>Original producer payload</summary><pre>{JSON.stringify(snapshot.record,null,2)}</pre></details>
    <button type="button" onClick={onClose}>Close feature snapshot</button>
  </section>;
}
