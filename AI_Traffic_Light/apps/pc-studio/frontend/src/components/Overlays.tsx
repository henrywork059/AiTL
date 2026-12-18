import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import { Icon } from "./Icon";
import { tooltipDescription, notificationPaused } from "../lib/overlayInteraction";

type Confirmation = { id: number; message: string; resolve: (approved: boolean) => void; trigger: HTMLElement | null };
type Toast = { id: number; message: string; kind: "success" | "info" | "warning" | "error"; remaining: number };
let confirmations: Confirmation[] = [];
let toasts: Toast[] = [];
let sequence = 0;
let mounted = false;
let revision = 0;
const listeners = new Set<() => void>();
const subscribe = (listener: () => void) => { listeners.add(listener); return () => { listeners.delete(listener); }; };
const snapshot = () => revision;
function publish() { revision++; listeners.forEach(listener => listener()); }
function ensureHost() {
  if (mounted) return;
  mounted = true;
  const host = document.createElement("div"); host.id = "mesh-overlays"; document.body.append(host);
  createRoot(host).render(<OverlayHost />);
}

/** Async confirmation: callers must await approval before mutating any data. */
export function confirmAction(message: string): Promise<boolean> {
  ensureHost();
  return new Promise(resolve => { confirmations.push({ id: ++sequence, message, resolve, trigger: document.activeElement instanceof HTMLElement ? document.activeElement : null }); publish(); });
}
export function notify(message: string, kind: Toast["kind"] = "info") {
  if (!message.trim() || toasts.some(item => item.message === message && item.kind === kind)) return;
  ensureHost();
  // Keep persistent warnings/errors; bounded informational backlog.
  if (kind === "info" || kind === "success") {
    const ordinary = toasts.filter(item => item.kind === "info" || item.kind === "success");
    if (ordinary.length >= 5) toasts = toasts.filter(item => item.id !== ordinary[0].id);
  }
  toasts = [...toasts, { id: ++sequence, message, kind, remaining: 10000 }]; publish();
}
export function useNotifications(error?: string | null, notice?: string | null) {
  useEffect(() => { if (error) notify(error, "error"); }, [error]);
  useEffect(() => { if (notice) notify(notice, "success"); }, [notice]);
}

function ToastItem({ toast }: { toast: Toast }) {
  const [remaining, setRemaining] = useState(toast.remaining);
  const [hovered,setHovered]=useState(false);
  const [focused,setFocused]=useState(false);
  const paused=notificationPaused(hovered,focused);
  useEffect(() => {
    if (paused || toast.kind === "warning" || toast.kind === "error") return;
    const start = performance.now();
    const timeout = window.setTimeout(() => { toasts = toasts.filter(item => item.id !== toast.id); publish(); }, remaining);
    return () => { clearTimeout(timeout); const rest = Math.max(0, remaining - (performance.now() - start)); toast.remaining = rest; setRemaining(rest); };
  }, [paused, toast]);
  return <article className={`toast ${toast.kind}`} role={toast.kind === "error" || toast.kind === "warning" ? "alert" : "status"} onPointerEnter={() => setHovered(true)} onPointerLeave={() => setHovered(false)} onFocus={() => setFocused(true)} onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget)) setFocused(false); }}>
    <Icon name="status" /><p>{toast.message}</p><button type="button" aria-label="Dismiss notification" onClick={() => { toasts = toasts.filter(item => item.id !== toast.id); publish(); }}><Icon name="close" /></button>
    {toast.kind !== "warning" && toast.kind !== "error" && <span className="toast-countdown" style={{ animationDuration: `${remaining}ms`, animationPlayState: paused ? "paused" : "running" }} key={remaining} />}
  </article>;
}

function ConfirmationDialog({ request }: { request: Confirmation }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const completed = useRef(false);
  function finish(approved: boolean) {
    if (completed.current) return;
    completed.current = true;
    dialog.current?.close();
    confirmations = confirmations.filter(item => item !== request); publish(); request.resolve(approved);
    if (request.trigger?.isConnected) request.trigger.focus();
  }
  useEffect(() => { dialog.current?.showModal(); dialog.current?.querySelector<HTMLButtonElement>("footer button")?.focus(); return () => { dialog.current?.close(); }; }, []);
  return <dialog ref={dialog} className="mesh-dialog" aria-labelledby="confirmation-title" aria-describedby="confirmation-message" onCancel={event => { event.preventDefault(); finish(false); }}>
    <header><h2 id="confirmation-title">Confirm action</h2><button type="button" aria-label="Close confirmation" onClick={() => finish(false)}><Icon name="close" /></button></header>
    <p id="confirmation-message">{request.message}</p>
    <p className="small-note">Simulation only · Physical outputs unavailable</p>
    <footer><button type="button" autoFocus onClick={() => finish(false)}>Cancel</button><button type="button" className="danger" onClick={() => finish(true)}>Confirm action</button></footer>
  </dialog>;
}

export function TooltipLayer() {
  const [tip, setTip] = useState<{ text: string; x: number; y: number; above: boolean } | null>(null);
  useEffect(() => {
    let timer: number | undefined;
    let target: HTMLElement | null = null;
    let nativeTitle: string | null = null;
    let oldDescription: string | null = null;
    const hide = () => { clearTimeout(timer); if (target) { if (nativeTitle !== null) target.title = nativeTitle; if (oldDescription === null) target.removeAttribute("aria-describedby"); else target.setAttribute("aria-describedby", oldDescription); } target = null; setTip(null); };
    const show = (event: Event) => {
      const next = event.target instanceof Element ? event.target.closest<HTMLElement>("[data-tooltip], [title]") : null;
      if (!next || next === target) return;
      hide(); target = next; nativeTitle = next.getAttribute("title"); oldDescription = next.getAttribute("aria-describedby");
      const text = next.dataset.tooltip || nativeTitle;
      if (!text) return;
      next.removeAttribute("title");
      const display = () => { if(target!==next||!next.isConnected)return; const rect = next.getBoundingClientRect(); const above = rect.bottom + 100 > innerHeight; next.setAttribute("aria-describedby", tooltipDescription(oldDescription)); setTip({ text, x: Math.min(Math.max(rect.x + rect.width / 2, 140), Math.max(140, innerWidth - 140)), y: above ? rect.top - 8 : rect.bottom + 8, above }); };
      if (event.type === "focusin" || (event instanceof PointerEvent && event.pointerType === "touch")) display(); else timer = window.setTimeout(display, 1500);
    };
    const leave = (event: Event) => {
      if (!target || !(event.target instanceof Node) || !target.contains(event.target)) return;
      if (event instanceof FocusEvent && event.relatedTarget instanceof Node && target.contains(event.relatedTarget)) return;
      if (event instanceof PointerEvent && ((event.relatedTarget instanceof Node && target.contains(event.relatedTarget)) || target.contains(document.activeElement))) return;
      hide();
    };
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") hide(); };
    document.addEventListener("pointerover", show); document.addEventListener("focusin", show); document.addEventListener("pointerdown", show); document.addEventListener("pointerout", leave); document.addEventListener("focusout", leave); document.addEventListener("keydown", escape); window.addEventListener("scroll", hide, true); window.addEventListener("resize", hide);
    return () => { hide(); document.removeEventListener("pointerover", show); document.removeEventListener("focusin", show); document.removeEventListener("pointerdown", show); document.removeEventListener("pointerout", leave); document.removeEventListener("focusout", leave); document.removeEventListener("keydown", escape); window.removeEventListener("scroll", hide, true); window.removeEventListener("resize", hide); };
  }, []);
  return tip && <div role="tooltip" id="mesh-tooltip" className={`mesh-tooltip ${tip.above ? "above" : "below"}`} style={{ left: tip.x, top: tip.y }}>{tip.text}</div>;
}

function OverlayHost() {
  useSyncExternalStore(subscribe, snapshot);
  const request = confirmations[0];
  return <>{request && <ConfirmationDialog key={request.id} request={request} />}<aside className="toast-stack" aria-label="Notifications">{toasts.map(toast => <ToastItem key={toast.id} toast={toast} />)}</aside></>;
}
