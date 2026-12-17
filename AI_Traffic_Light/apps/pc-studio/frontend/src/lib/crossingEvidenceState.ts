type Verification = {state:string;model_id:string|null;minimum_distinct_frames:number;minimum_span_ms:number;max_age_ms:number;sources:{source_id:string;distinct_positive_frames:number;span_ms:number;valid_for_ms:number}[]};

/** Read-only conservative projection of the producer's verification summary. */
export function crossingVerification(verification:Verification|null|undefined, elapsed:number) {
  const empty={state:"unavailable",model:null,sources:[] as {source_id:string;distinct_positive_frames:number;span_ms:number;valid_for_ms:number;qualifies:boolean}[],nextExpiry:0};
  if (!verification || !Number.isFinite(elapsed) || elapsed<0 || elapsed>5000 ||
      !["confirmed","candidate","not_confirmed"].includes(verification.state) ||
      !Number.isSafeInteger(verification.minimum_distinct_frames) || verification.minimum_distinct_frames<2 ||
      !Number.isFinite(verification.minimum_span_ms) || verification.minimum_span_ms<1000 ||
      !Number.isFinite(verification.max_age_ms) || verification.max_age_ms<=0 ||
      !Array.isArray(verification.sources)) return empty;
  const rows=verification.sources;
  if (rows.some(row=>!row || typeof row.source_id!=="string" || !row.source_id ||
      !Number.isSafeInteger(row.distinct_positive_frames) || row.distinct_positive_frames<1 ||
      !Number.isFinite(row.span_ms) || row.span_ms<0 || row.span_ms>verification.max_age_ms ||
      !Number.isFinite(row.valid_for_ms) || row.valid_for_ms<0 || row.valid_for_ms>verification.max_age_ms) ||
      new Set(rows.map(row=>row.source_id)).size!==rows.length) return empty;
  if (rows.length && (typeof verification.model_id!=="string" || !verification.model_id)) return empty;
  const sources=rows.filter(row=>Math.min(row.valid_for_ms,5000)>elapsed).map(row=>({...row,
    qualifies:row.distinct_positive_frames>=verification.minimum_distinct_frames && row.span_ms>=verification.minimum_span_ms}));
  const confirmed=verification.state==="confirmed" && sources.some(row=>row.qualifies);
  const state=confirmed?"confirmed":sources.length?"candidate":verification.state==="not_confirmed" && !rows.length?"not_confirmed":"unavailable";
  return {state,model:sources.length?verification.model_id:null,sources,nextExpiry:sources.length?Math.min(5000,...sources.map(row=>row.valid_for_ms)):0};
}

export function currentPriorityRequest(remaining:unknown, elapsed:number):boolean {
  return typeof remaining==="number" && Number.isFinite(remaining) && Number.isFinite(elapsed) && elapsed>=0 && elapsed<Math.min(remaining,5000);
}
