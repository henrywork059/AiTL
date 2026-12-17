import { useState } from "react";
import { usePresentation } from "../lib/PresentationContext";
import type { AppPageId } from "../types/app";

const STEPS: { title: string; description: string; page: AppPageId }[] = [
  { title: "Network overview", description: "Select a physical or simulated junction and inspect its source and freshness.", page: "network" },
  { title: "Inspect source", description: "Open Vision to inspect the assigned camera. Availability depends on the source.", page: "network" },
  { title: "Explore technology", description: "Explain the problem, approach and intended benefit of a feature.", page: "technology" },
  { title: "Review evidence", description: "Review a stored simulation and its assumptions. Field validation remains unverified.", page: "evidence" },
];
export function PresentationGuide({ onOpen }: { onOpen: (page: AppPageId) => void }) {
  const { active, t } = usePresentation();
  const [step, setStep] = useState(0);
  if (!active) return null;
  return <details className="mesh-presentation-guide">
    <summary>{t("Presentation guide")}</summary>
    <div className="mesh-tool-nav">{STEPS.map((s, i) => <button key={s.title} type="button" aria-pressed={i === step}
      onClick={() => { setStep(i); onOpen(s.page); }}>{i + 1}. {t(s.title)}</button>)}</div>
    <p>{t(STEPS[step].description)}</p>
  </details>;
}
