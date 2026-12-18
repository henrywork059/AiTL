import { useMapRuntime } from "../../lib/MapViewContext";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { useWorkspaceVisible } from "../../lib/WorkspaceVisibility";
import { usePresentation } from "../../lib/PresentationContext";
import { NetworkMapRenderer } from "./NetworkMapRenderer";
import { mapAlertNodes, type MapLink, type MapOverlay, type NetworkMapNode } from "../../lib/networkMapModel";
import "./networkMap.css";
import type { JunctionPosition } from "../../types/junctionNetwork";
import type { MapSimulation } from "./NetworkSimulationVisuals";

type Props = {
  nodes: NetworkMapNode[]; links: MapLink[]; selected: string | null;
  onSelect: (id: string) => void;
  simulation?: MapSimulation | null;
  onDetailChange?: (detail: "far" | "middle" | "near") => void;
  onMove?: (id: string, position: JunctionPosition) => void;
};


export function NetworkMap({ nodes, links, selected, onSelect, simulation = null, onMove, onDetailChange }: Props) {
  const { t } = usePresentation();
  const visible = useWorkspaceVisible();
  const runtime=useMapRuntime();
  const surface = useRef<HTMLDivElement>(null);
  const renderer = useRef<NetworkMapRenderer | null>(null);
  const labels = useRef(new Map<string, HTMLButtonElement>());
  const selectRef = useRef(onSelect); selectRef.current = onSelect;
  const detailRef=useRef(onDetailChange);detailRef.current=onDetailChange;
  const [detail,setDetail]=useState<"far"|"middle"|"near">("far");
  const [deviceStatus,setDeviceStatus]=useState<"loading"|"loaded"|"unavailable">("loading");
  const drag = useRef<{ id: string; pointer: number; x: number; y: number; moved: boolean } | null>(null);
  const suppressClick = useRef(false);
  const [editing, setEditing] = useState(false);
  const [failed, setFailed] = useState(false);
  const [linksVisible, setLinksVisible] = useState(true);
  const [overlay, setOverlay] = useState<MapOverlay>("overview");
  const [query, setQuery] = useState("");
  const linked = new Set(links.filter(link => link.enabled).flatMap(link => [link.source_intersection_id, link.destination_intersection_id]));
  const alerts = mapAlertNodes(nodes);
  const selectedNode = nodes.find(node=>node.id===selected);
  const matches = nodes.filter(node => `${node.label} ${node.id}`.toLowerCase().includes(query.trim().toLowerCase()) || node.id === selected);
  // Layout cleanup of the retired workspace runs before the next visible map acquires a context.
  useLayoutEffect(() => {
    if (!visible || failed || !surface.current) return;
    let instance: NetworkMapRenderer | null = null;
    const host = surface.current;
    const lost = (event: Event) => {
      event.preventDefault(); if(instance)runtime.current.pose=instance.snapshotPose();renderer.current = null; instance?.dispose();runtime.current.instance=null;instance = null; setFailed(true);
    };
    host.addEventListener("webglcontextlost", lost, true);
    try {
      const labelFor=(id:string)=>labels.current.get(id),select=(id:string)=>selectRef.current(id),changed=(next:"far"|"middle"|"near")=>{setDetail(next);detailRef.current?.(next);};
      instance=runtime.current.instance;
      if(instance)instance.attach(host,labelFor,select,changed,setDeviceStatus);
      else {setDeviceStatus("loading");instance=new NetworkMapRenderer(host,labelFor,select,changed,setDeviceStatus);if(runtime.current.pose)instance.restorePose(runtime.current.pose);runtime.current.instance=instance;}
      // Replace the prior workspace's entire scene before its next rendered frame.
      instance.update(nodes,links,selected,linksVisible,overlay);instance.updateSimulation(simulation,nodes);
      renderer.current = instance;
    } catch { instance?.dispose(); runtime.current.instance=null; instance=null; renderer.current=null; setFailed(true); }
    return () => {
      host.removeEventListener("webglcontextlost", lost, true);
      if(instance)runtime.current.pose=instance.snapshotPose();
      renderer.current = null; instance?.suspend();
    };
  }, [visible, failed, runtime]);
  useEffect(() => {
    if (visible && !failed) renderer.current?.update(nodes, links, selected, linksVisible, overlay);
  }, [nodes, links, selected, linksVisible, overlay, failed, visible]);
  useEffect(() => {
    if (visible && !failed) renderer.current?.updateSimulation(simulation, nodes);
  }, [simulation, nodes, failed, visible]);

  function focus(id: string) { onSelect(id); renderer.current?.focus(id); }
  return <section className="network-map" aria-label="Schematic junction network">
    <div className="network-map-toolbar">
      <span className="status-pill muted" data-map-detail={detail}>{failed ? "Map detail unavailable" : detail==="far"?"Network overview":detail==="middle"?"Local roads and signals":"Junction detail"}</span>
      <div className="network-map-overlays" aria-label="Map overlays">
        {(["overview", "intelligence", "perception", "cooperation"] as const).map(item =>
          <button type="button" key={item} aria-pressed={overlay === item} onClick={() => setOverlay(item)}>{t(item)}</button>)}
      </div>
      {overlay !== "overview" && <p className="small-note">{overlay === "cooperation" ? "Orange: enabled configured link only; no live transfer claimed." : overlay === "intelligence" ? "Blue: current decision evidence; gray: unavailable." : "Blue: observed; orange: configured or connected only; gray: unavailable."}</p>}
      <div className="network-map-tools" aria-label="Map controls">
        <button type="button" onClick={() => renderer.current?.view(true)} disabled={failed}>{t("Plan")}</button>
        <button type="button" onClick={() => renderer.current?.view(false)} disabled={failed}>{t("Tilt")}</button>
        <button type="button" onClick={() => renderer.current?.fit()} disabled={failed}>{t("Fit")}</button>
        <button type="button" onClick={() => selected && renderer.current?.focus(selected)} disabled={failed || !selected}>{t("Focus")}</button>
      </div>
      {onMove && <label className="inline-toggle"><input type="checkbox" checked={editing} onChange={e => setEditing(e.target.checked)} /> Move junction labels</label>}
      <label className="inline-toggle"><input type="checkbox" checked={linksVisible} onChange={e => setLinksVisible(e.target.checked)} /> {t("Logical links")}</label>
      <label className="network-map-picker">{t("Search junctions")}<input type="search" value={query} onChange={e => setQuery(e.target.value)} /></label>
      <label className="network-map-picker">{t("Junction")}
        <select value={selected ?? ""} onChange={e => { if (e.target.value) focus(e.target.value); }}>
          <option value="">{t("Select junction")}</option>
          {matches.map(node => <option key={node.id} value={node.id}>{node.label} · {node.kind}</option>)}
        </select>
      </label>
    </div>
    <div className="network-map-discoverability">
      {selectedNode && <div className="network-map-selection"><strong>Selected: {selectedNode.label}</strong><span>{selectedNode.kind} · {selectedNode.sourceState} · {selectedNode.observed ? "observed" : "no current observation"}</span><button type="button" onClick={()=>focus(selectedNode.id)}>Locate selected</button></div>}
      {alerts.length > 0 && <section aria-label="Junctions with warnings" className="network-map-alerts"><strong>Junction warnings · {alerts.length}</strong><ul>{alerts.map(node=><li key={node.id}><button type="button" onClick={()=>focus(node.id)}>{node.label}</button><div>{node.alerts?.length ? node.alerts.map((a,i)=><p key={i}><strong>{a.severity === "critical" ? "Critical" : a.severity === "warning" ? "Warning" : "Info"}: </strong>{a.message}</p>) : <p>Warning reported; inspect junction.</p>}</div></li>)}</ul></section>}
    </div>
    {failed ? <div className="network-map-fallback" role="status">
      <strong>3D map unavailable</strong><p>Select a junction from the list to continue.</p><button type="button" onClick={() => setFailed(false)}>Retry 3D map</button>
      {matches.map(node => <button key={node.id} type="button" onClick={() => onSelect(node.id)}>{node.label} · {node.kind}</button>)}
    </div> : <div ref={surface} className="network-map-surface" tabIndex={0}
      aria-label="Interactive schematic. Use arrow keys to pan, plus or minus to zoom, and Home to fit."
      onKeyDown={e => {
        if (e.target === e.currentTarget && renderer.current?.key(e.key)) e.preventDefault();
      }}>
      <div className="network-map-labels">
        {nodes.map(node => <button type="button" key={node.id}
          ref={el => { if (el) labels.current.set(node.id, el); else labels.current.delete(node.id); }}
          className={`network-map-label ${node.id === selected ? "is-selected" : ""} ${node.warning ? "has-warning" : ""}`}
          aria-pressed={node.id === selected}
          onPointerDown={e => {
            if (!onMove || !editing || e.button !== 0) return;
            e.stopPropagation(); suppressClick.current = false;
            drag.current = { id: node.id, pointer: e.pointerId, x: e.clientX, y: e.clientY, moved: false };
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={e => {
            const d = drag.current;
            if (!d || d.pointer !== e.pointerId) return;
            const dx = e.clientX - d.x, dy = e.clientY - d.y;
            if (Math.hypot(dx, dy) > 5) d.moved = true;
            if (d.moved) e.currentTarget.style.translate = dx + "px " + dy + "px";
          }}
          onPointerUp={e => {
            const d = drag.current;
            if (!d || d.pointer !== e.pointerId) return;
            drag.current = null; e.currentTarget.style.translate = "";
            if (d.moved) {
              suppressClick.current = true;
              const position = renderer.current?.positionAt(e.clientX, e.clientY);
              if (position) onMove?.(d.id, position);
            }
          }}
          onPointerCancel={e => { drag.current = null; e.currentTarget.style.translate = ""; }}
          onClick={() => { if (suppressClick.current) { suppressClick.current = false; return; } onSelect(node.id); }}>
          <strong>{node.label}</strong><span>{overlay === "perception" ? node.sourceState :
            overlay === "intelligence" ? (node.decision?.replaceAll("_", " ") ?? "Decision unavailable") :
            overlay === "cooperation" ? (linked.has(node.id) ? "Configured topology" : "No enabled link") : `${node.kind} · ${node.observed ? "observed" : "no observation"}`}</span>
        </button>)}
      </div>
      {!nodes.length && <div className="network-map-empty">No configured junctions</div>}
    </div>}
    {!failed && deviceStatus === "unavailable" && nodes.some(node=>Boolean(node.geometry?.sensors?.length)) && <p className="small-note" role="status">MD-01 model unavailable; schematic sensor placeholders are shown.</p>}
    <p className="network-map-caption">{t("Schematic positions · dashed lines are configured links · drag to rotate, right-drag to pan, scroll to zoom. Signals show prototype phases where available.")}{onMove && " Enable label movement to reposition a draft junction."}{simulation && " Road users show synthetic scene positions."}</p>
  </section>;
}
