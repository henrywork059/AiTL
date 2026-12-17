import { useEffect, useRef, useState } from "react";
import { NetworkMapRenderer } from "./NetworkMapRenderer";
import type { MapLink, NetworkMapNode } from "../../lib/networkMapModel";
import "./networkMap.css";
import type { MapSimulation } from "./NetworkSimulationVisuals";

type Props = {
  nodes: NetworkMapNode[]; links: MapLink[]; selected: string | null;
  onSelect: (id: string) => void;
  simulation?: MapSimulation | null;
};
type Overlay = "overview" | "intelligence" | "perception" | "cooperation";

export function NetworkMap({ nodes, links, selected, onSelect, simulation = null }: Props) {
  const surface = useRef<HTMLDivElement>(null);
  const renderer = useRef<NetworkMapRenderer | null>(null);
  const labels = useRef(new Map<string, HTMLButtonElement>());
  const selectRef = useRef(onSelect); selectRef.current = onSelect;
  const [failed, setFailed] = useState(false);
  const [linksVisible, setLinksVisible] = useState(true);
  const [overlay, setOverlay] = useState<Overlay>("overview");
  useEffect(() => {
    if (!surface.current) return;
    let instance: NetworkMapRenderer | null = null;
    const host = surface.current;
    const lost = (event: Event) => {
      event.preventDefault(); renderer.current = null; instance?.dispose(); instance = null; setFailed(true);
    };
    host.addEventListener("webglcontextlost", lost, true);
    try {
      instance = new NetworkMapRenderer(host, id => labels.current.get(id), id => selectRef.current(id));
      renderer.current = instance;
    } catch { setFailed(true); }
    return () => {
      host.removeEventListener("webglcontextlost", lost, true);
      renderer.current = null; instance?.dispose();
    };
  }, []);
  useEffect(() => {
    if (!failed) renderer.current?.update(nodes, links, selected, linksVisible);
  }, [nodes, links, selected, linksVisible, failed]);
  useEffect(() => {
    if (!failed) renderer.current?.updateSimulation(simulation, nodes);
  }, [simulation, nodes, failed]);

  function focus(id: string) { onSelect(id); renderer.current?.focus(id); }
  return <section className="network-map" aria-label="Schematic junction network">
    <div className="network-map-toolbar">
      <div className="network-map-overlays" aria-label="Map overlays">
        {(["overview", "intelligence", "perception", "cooperation"] as const).map(item =>
          <button type="button" key={item} aria-pressed={overlay === item} onClick={() => setOverlay(item)}>{item}</button>)}
      </div>
      <div className="network-map-tools" aria-label="Map controls">
        <button type="button" onClick={() => renderer.current?.view(true)} disabled={failed}>Plan</button>
        <button type="button" onClick={() => renderer.current?.view(false)} disabled={failed}>Tilt</button>
        <button type="button" onClick={() => renderer.current?.fit()} disabled={failed}>Fit</button>
        <button type="button" onClick={() => selected && renderer.current?.focus(selected)} disabled={failed || !selected}>Focus</button>
      </div>
      <label className="inline-toggle"><input type="checkbox" checked={linksVisible} onChange={e => setLinksVisible(e.target.checked)} /> Logical links</label>
      <label className="network-map-picker">Junction
        <select value={selected ?? ""} onChange={e => { if (e.target.value) focus(e.target.value); }}>
          <option value="">Select junction</option>
          {nodes.map(node => <option key={node.id} value={node.id}>{node.label} · {node.kind}</option>)}
        </select>
      </label>
    </div>
    {failed ? <div className="network-map-fallback" role="status">
      <strong>3D map unavailable</strong><p>Select a junction from the list to continue.</p>
      {nodes.map(node => <button key={node.id} type="button" onClick={() => onSelect(node.id)}>{node.label} · {node.kind}</button>)}
    </div> : <div ref={surface} className="network-map-surface" tabIndex={0}
      aria-label="Interactive schematic. Use arrow keys to pan, plus or minus to zoom, and Home to fit."
      onKeyDown={e => {
        if (e.target === e.currentTarget && renderer.current?.key(e.key)) e.preventDefault();
      }}>
      <div className="network-map-labels">
        {nodes.map(node => <button type="button" key={node.id}
          ref={el => { if (el) labels.current.set(node.id, el); else labels.current.delete(node.id); }}
          className={`network-map-label ${node.id === selected ? "is-selected" : ""} ${node.warning ? "has-warning" : ""}`}
          aria-pressed={node.id === selected} onClick={() => onSelect(node.id)}>
          <strong>{node.label}</strong><span>{overlay === "perception" ? node.sourceState :
            overlay === "intelligence" ? (node.decision?.replaceAll("_", " ") ?? "Decision unavailable") :
            overlay === "cooperation" ? "Configured topology" : `${node.kind} · ${node.observed ? "observed" : "no observation"}`}</span>
        </button>)}
      </div>
      {!nodes.length && <div className="network-map-empty">No configured junctions</div>}
    </div>}
    <p className="network-map-caption">Schematic positions · dashed lines are configured links · drag to rotate, right-drag to pan, scroll to zoom. Signals show prototype phases where available.{simulation && " Road users show synthetic scene positions."}</p>
  </section>;
}
