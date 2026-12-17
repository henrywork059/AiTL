import { useEffect, useMemo, useState } from "react";
import { NetworkMap } from "../components/network/NetworkMap";
import { fetchJunctionNetworkOverview } from "../lib/junctionNetworkApi";
import { mapNode } from "../lib/networkMapModel";
import type { JunctionNetworkOverview } from "../types/junctionNetwork";
import type { AppPageId } from "../types/app";

export function NetworkPage({ onOpen }: { onOpen: (page: AppPageId) => void }) {
  const [overview, setOverview] = useState<JunctionNetworkOverview | null>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    void fetchJunctionNetworkOverview(controller.signal).then(next => {
      if (controller.signal.aborted) return;
      setOverview(next); setSelected(next.network.active_intersection_id); setError(null);
    }).catch(reason => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : "Network unavailable."); });
    return () => controller.abort();
  }, []);
  const nodes = useMemo(() => overview?.junctions.map(mapNode) ?? [], [overview]);
  const current = overview?.junctions.find(node => node.id === selected);
  return <div className="page-stack">
    {error && <p className="error-message" role="alert">{error}</p>}
    {!overview && !error && <p role="status">Loading network…</p>}
    <NetworkMap nodes={nodes} links={overview?.links ?? []} selected={selected} onSelect={setSelected} />
    <section className="panel">
      <div className="panel-header"><h2>{current?.label ?? "Junction inspection"}</h2>
        <button type="button" onClick={() => onOpen("junction_network")}>Open network builder</button></div>
      {current ? <p>{current.id} · {current.camera_count} assigned sources</p> : <p>Select a configured junction to inspect it.</p>}
    </section>
  </div>;
}
