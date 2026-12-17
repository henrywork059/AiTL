import { useState } from "react";
import { usePresentation } from "../lib/PresentationContext";
import type { AppPageId } from "../types/app";

const STEPS: { title: string; description: string; page: AppPageId }[] = [
  { title: "Physical model demonstration", description: "Start with the configured physical model. Check the assigned camera and evidence status before showing a response.", page: "network" },
  { title: "Inspect source", description: "Inspect the selected junction camera. Availability depends on the source.", page: "live_ai" },
  { title: "Explore technology", description: "Explain the problem, approach and intended benefit of a feature.", page: "technology" },
  { title: "Review evidence", description: "Review a stored simulation and its assumptions. Field validation remains unverified.", page: "evidence" },
];
export function PresentationGuide({ onOpen }: { onOpen: (page: AppPageId) => void }) {
  const { active, t } = usePresentation();
  const [step, setStep] = useState(0);
  if (!active) return null;
  return <details open className="mesh-presentation-guide">
    <summary>{t("Presentation guide")}</summary>
    <div className="mesh-tool-nav">{STEPS.map((s, i) => <button key={s.title} type="button" aria-pressed={i === step}
      onClick={() => { setStep(i); onOpen(s.page); }}>{i + 1}. {t(s.title)}</button>)}</div>
    <p>{t(STEPS[step].description)}</p><p className="small-note">{t("These shortcuts navigate only; they never start a simulation or change signals.")}</p>
  </details>;
}
