import { useEffect, useRef, useState } from "react";
import { API_BASE } from "../api";
import { apiErrorMessage, requestJsonStrict } from "../lib/apiClient";
import { useDraftExitGuard } from "../lib/useDraftExitGuard";
import { confirmAction, useNotifications } from "./Overlays";
type Policy={source_id:string;occupancy_max_records:number|null;flow_max_records:number|null;max_age_seconds:number|null};
type Configuration={schema_version:1;policies:Policy[];controller_max_events?:number|null};

export function SourceRetention() {
  const [applied,setApplied]=useState<Configuration|null>(null),[draft,setDraft]=useState<Configuration|null>(null);
  const [busy,setBusy]=useState(false),[message,setMessage]=useState<string|null>(null),[error,setError]=useState<string|null>(null);
  useNotifications(error,message);
  const inFlight=useRef(false);
  const dirty=Boolean(applied&&draft&&JSON.stringify(applied)!==JSON.stringify(draft));
  useDraftExitGuard(dirty||busy);
  useEffect(()=>{const controller=new AbortController();void requestJsonStrict<Configuration>(API_BASE+"/api/settings/source-retention",{signal:controller.signal}).then(value=>{if(!controller.signal.aborted){setApplied(value);setDraft(structuredClone(value));}}).catch(reason=>{if(!controller.signal.aborted)setError(apiErrorMessage(reason));});return ()=>controller.abort();},[]);
  async function save(prune:boolean) {
    if(!draft||!applied||inFlight.current)return;
    inFlight.current=true;setBusy(true);setError(null);setMessage(null);
    try{
    if(!await confirmAction(prune?"Apply these source retention limits and permanently prune matching occupancy/flow and explicitly limited controller-event metadata now? This cannot be undone without separately exported history. Removed-crossing archives and other saved data are excluded.":"Save these retention limits? Routine compaction will permanently prune matching occupancy/flow and explicitly limited controller-event metadata. Empty limits retain existing global policy."))return;
      if(prune){await requestJsonStrict(API_BASE+"/api/settings/source-retention/apply",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({configuration:draft,expected_configuration:applied,confirmed:true})});}
      else {await requestJsonStrict(API_BASE+"/api/settings/source-retention",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({configuration:draft,expected_configuration:applied,confirmed:true})});}
      const next=await requestJsonStrict<Configuration>(API_BASE+"/api/settings/source-retention");setApplied(next);setDraft(structuredClone(next));
      setMessage(prune?"Source policy saved and metadata compaction completed.":"Source policy saved. Routine compaction checks limits every 250 occupancy/controller records or 500 flow records; there is no wall-clock deletion guarantee while recording is idle.");
    }catch(reason){setError(apiErrorMessage(reason,"Retention operation failed.")+" A policy or some metadata collections may already be applied. Reload and inspect history before retrying.");}
    finally{inFlight.current=false;setBusy(false);}
  }
  function update(index:number,patch:Partial<Policy>){setDraft(current=>current?{...current,policies:current.policies.map((policy,i)=>i===index?{...policy,...patch}:policy)}:current);}
  return <section className="panel page-stack"><h2>Source metadata retention</h2><p>Limits apply only to occupancy and flow metadata for the exact source ID. Unknown sources retain the existing global caps. Controller event limits are separate per archive; an empty controller limit preserves existing history. Empty fields keep the global policy. Deletion takes place during routine compaction or explicit pruning; idle expiry is not guaranteed. Export any history you need before applying limits. Removing a policy cannot recover deleted records.</p>
    {!draft&&<p role="status">Retention configuration unavailable.</p>}
    {draft&&<fieldset disabled={busy}><legend>Metadata limits</legend><label>Controller events per archive (2000–200000; empty preserves history)<input type="number" min={2000} max={200000} step={1} value={draft.controller_max_events??""} onChange={event=>{const capacity=event.target.valueAsNumber;if(event.target.value==="")setDraft({...draft,controller_max_events:null});else if(Number.isSafeInteger(capacity)&&capacity>=2000&&capacity<=200000)setDraft({...draft,controller_max_events:capacity});else setError("Enter a controller limit within 2000–200000.");}} /></label>{draft.policies.map((policy,index)=><fieldset key={index}><legend>Source {index+1}</legend><label>Source ID<input value={policy.source_id} maxLength={64} onChange={event=>update(index,{source_id:event.target.value})}/></label>
      {([["occupancy_max_records","Occupancy records",100,200000],["flow_max_records","Flow records",100,500000],["max_age_seconds","Maximum age (seconds)",60,31536000]] as const).map(([field,label,min,max])=><label key={field}>{label}<input type="number" min={min} max={max} step={1} placeholder="Global policy" value={policy[field]??""} onChange={event=>{const number=event.target.valueAsNumber;if(event.target.value==="")update(index,{[field]:null});else if(Number.isSafeInteger(number)&&number>=min&&number<=max)update(index,{[field]:number});else setError("Enter an integer within the displayed retention limits.");}}/></label>)}
      <button type="button" onClick={()=>setDraft(current=>current?{...current,policies:current.policies.filter((_,i)=>i!==index)}:current)}>Remove source policy</button></fieldset>)}
      <button type="button" disabled={draft.policies.length>=128} onClick={()=>setDraft(current=>current?{...current,policies:[...current.policies,{source_id:"",occupancy_max_records:null,flow_max_records:null,max_age_seconds:null}]}:current)}>Add source policy</button>
      <button type="button" disabled={!dirty} onClick={()=>void save(false)}>Save source limits…</button><button type="button" onClick={()=>void save(true)}>Apply limits and prune metadata…</button>
      <button type="button" onClick={async()=>{if(!dirty||await confirmAction("Discard unsaved retention limits and reload the applied policy?")){try{const value=await requestJsonStrict<Configuration>(API_BASE+"/api/settings/source-retention");setApplied(value);setDraft(structuredClone(value));setError(null);}catch(reason){setError(apiErrorMessage(reason));}}}}>Reload applied limits</button>
    </fieldset>}{message&&<p role="status">{message}</p>}{error&&<p className="error-message" role="alert">{error}</p>}
  </section>;
}
