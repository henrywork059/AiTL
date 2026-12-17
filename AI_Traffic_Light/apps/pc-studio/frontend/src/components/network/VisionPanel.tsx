import { useWorkspaceVisible } from "../../lib/WorkspaceVisibility";
import { usePresentation } from "../../lib/PresentationContext";
import { lazy, Suspense, useEffect, useRef } from "react";
import type { VisionOverview } from "../../lib/networkObservation";
import type { CameraStatus } from "../../types";
import type { JunctionOverviewNode } from "../../types/junctionNetwork";

const LiveAiPage = lazy(() => import("../../pages/LiveAiPage").then(module => ({ default: module.LiveAiPage })));
export type VisionMode = "closed" | "pinned" | "expanded";
export function VisionPanel({ node, mode, sourceId, cameraStatus, overview, onMode, onSource }: {
  node: JunctionOverviewNode; mode: Exclude<VisionMode, "closed">; sourceId: string | null;
  cameraStatus: CameraStatus | null; overview: VisionOverview | null; onMode: (mode: VisionMode) => void; onSource: (id: string) => void;
}) {
  const { t } = usePresentation();
  const visible=useWorkspaceVisible();
  const dialog=useRef<HTMLDialogElement>(null);
  useEffect(()=>{
    const element=dialog.current;if(!element)return;
    if(!visible) {if(element.open)element.close();return;}
    if(mode==="expanded") { if(element.open)element.close();element.showModal(); }
    else { if(element.open)element.close();element.setAttribute("open",""); }
  },[mode,visible]);
  useEffect(()=>()=>{dialog.current?.close();},[]);
  const preferred = sourceId && node.source_ids.includes(sourceId) ? sourceId :
    node.primary_source_id && node.source_ids.includes(node.primary_source_id) ? node.primary_source_id : node.source_ids[0] ?? null;
  return <dialog ref={dialog} className={`mesh-vision-panel ${mode === "expanded" ? "is-expanded" : ""}`} aria-label="Junction Vision"
    onCancel={event => {event.preventDefault();onMode("pinned");}}>
    <header className="mesh-vision-header">
      <div><h2>{t("Vision")} · {node.label}</h2><p className="small-note">{t("Assigned camera preview · read-only")}</p></div>
      <div className="button-row wrap-row">
        <button type="button" onClick={() => onMode(mode === "expanded" ? "pinned" : "expanded")}>{mode === "expanded" ? t("Pin to map") : t("Expand")}</button>
        <button type="button" onClick={() => onMode("closed")}>{t("Close")}</button>
      </div>
    </header>
    <Suspense fallback={<p role="status">Loading Vision…</p>}>
      <LiveAiPage zones={[]} cameraStatus={cameraStatus} context={{ sourceIds: node.source_ids, preferredSourceId: preferred, junctionId:node.id }} suppliedOverview={overview} onSourceChange={onSource} />
    </Suspense>
  </dialog>;
}
