import { PAGE_DETAILS } from "../constants/appNavigation";
import type { AppPageId } from "../types/app";

export function WorkspaceLanding({ title, description, pages, onOpen }: {
  title: string; description: string; pages: AppPageId[]; onOpen: (page: AppPageId) => void;
}) {
  return <section className="panel page-stack">
    <div><h2>{title}</h2><p className="placeholder-copy">{description}</p></div>
    <div className="mesh-card-grid">{pages.map(page => <button className="mesh-workspace-card" type="button" key={page} onClick={() => onOpen(page)}>
      <strong>{PAGE_DETAILS[page].label}</strong><span>{PAGE_DETAILS[page].description}</span>
    </button>)}</div>
  </section>;
}
