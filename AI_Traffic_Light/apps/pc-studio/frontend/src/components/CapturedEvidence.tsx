import { useState } from "react";
import { fetchDatasetCapturesStrict } from "../api";
import { apiErrorMessage } from "../lib/apiClient";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { CaptureSummary } from "../types";
const generation=(value:unknown)=>typeof value==="number"&&Number.isSafeInteger(value)&&value>=0;
export function captureEvidenceClass(record:CaptureSummary):string {
  const identity=generation(record.session_generation)&&generation(record.mode_generation);
  if(identity&&record.origin==="upload"&&record.observation_provenance==="esp32_stream"&&generation(record.source_epoch))return "Recorded ESP32-camera capture — prototype image, not independently verified field evidence";
  if(record.origin==="simulation")return "Illustrative/synthetic camera capture — not field evidence";
  if(record.observation_provenance==="external_upload")return "Supplied receiver image — physical-camera origin not independently established";
  return "Recorded capture — observation provenance unavailable or incomplete";
}
export function CapturedEvidence({onInspect}:{onInspect?:(id:string)=>void}) {
  const [records,setRecords]=useState<CaptureSummary[]|null>(null),[total,setTotal]=useState<number|null>(null);
  const [error,setError]=useState<string|null>(null),[busy,setBusy]=useState(false);
  const {runNow}=useSerialPolling(async context=>{
    setBusy(true);setError(null);
    try{const data=await fetchDatasetCapturesStrict(50,context.signal);if(!context.isCurrent())return;
      if(!Array.isArray(data.captures)||!Number.isSafeInteger(data.total)||data.total<data.captures.length)throw Error("Capture listing contract unavailable.");
      if(data.captures.some(record=>!record.capture_id||!record.source_id)||new Set(data.captures.map(record=>record.capture_id)).size!==data.captures.length)throw Error("Ambiguous capture identity.");
      setRecords(data.captures);setTotal(data.total);
    }catch(reason){if(context.isCurrent()){setRecords(null);setTotal(null);setError(apiErrorMessage(reason));}}
    finally{setBusy(false);}
  },30000,{enabled:false});
  return <section className="panel page-stack"><h2>Recorded source captures</h2><p>Existing local capture metadata. Camera provenance identifies the recorded producer; it does not independently verify accuracy, waiting time, physical signal feedback or traffic benefit. Legacy uploads without observation identity remain unqualified. Images are opened only through explicit record inspection.</p>
    <button type="button" disabled={busy} onClick={()=>void runNow()}>Read saved capture evidence</button>
    {error&&<p role="alert" className="error-message">{error}</p>}{records&&<><p>{records.length} returned / {total} saved, query cap 50.</p>{records.length?records.map(record=><article className="mesh-history-event" key={record.capture_id}><strong>{record.capture_id}</strong><p>{captureEvidenceClass(record)}</p><dl className="mesh-description"><dt>Source / frame</dt><dd>{record.source_id} / {record.source_frame_number}</dd><dt>PC receive time</dt><dd>{new Date(record.source_received_at_ms).toLocaleString()}</dd><dt>Saved time</dt><dd>{new Date(record.captured_at_ms).toLocaleString()}</dd><dt>Image dimensions / bytes</dt><dd>{record.width} × {record.height} px / {record.size_bytes}</dd><dt>Recorded SHA-256</dt><dd>{record.content_sha256??"Unavailable"}</dd><dt>Independent verification</dt><dd>Unavailable</dd></dl>{onInspect&&<button type="button" onClick={()=>onInspect(record.capture_id)}>Inspect exact capture</button>}</article>):<p>No saved capture records returned.</p>}</>}
  </section>;
}
