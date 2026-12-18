export function regionDraftChanged(saved: {id:string;label:string;type:string;polygon:number[][]} | null, draft: {id:string;label:string;type:string;polygon:number[][]}): boolean {
  return saved ? saved.id !== draft.id || saved.label !== draft.label || saved.type !== draft.type || JSON.stringify(saved.polygon) !== JSON.stringify(draft.polygon) : Boolean(draft.id || draft.label || draft.polygon.length);
}
