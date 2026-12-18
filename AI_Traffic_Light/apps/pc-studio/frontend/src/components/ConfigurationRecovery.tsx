import { useRef, useState } from "react";
import { confirmAction, useNotifications } from "./Overlays";
import { apiErrorMessage } from "../lib/apiClient";
import { CONFIGURATION_SECTIONS, decodeConfigurationBackup, fetchConfigurationBackup, recoverConfiguration, type ConfigurationSection } from "../lib/configurationRecoveryApi";

export function ConfigurationRecovery({onRecovered}:{onRecovered:(section:ConfigurationSection)=>void}) {
  const [staged,setStaged]=useState<Awaited<ReturnType<typeof decodeConfigurationBackup>>|null>(null);
  const [section,setSection]=useState<ConfigurationSection>("runtime");
  const [message,setMessage]=useState<string|null>(null);
  const [error,setError]=useState<string|null>(null);
  const [busy,setBusy]=useState(false);
  useNotifications(error,message);
  const busyRef=useRef(false);
  async function task(work:()=>Promise<void>) {
    if(busyRef.current)return;
    busyRef.current=true;setBusy(true);setError(null);setMessage(null);
    try {await work();}catch(reason){setError(apiErrorMessage(reason,"Configuration operation failed."));}
    finally{busyRef.current=false;setBusy(false);}
  }
  async function backup() {
    const value=await fetchConfigurationBackup();
    await decodeConfigurationBackup(value);
    const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:"application/json"}));
    const link=document.createElement("a");link.href=url;link.download="MESH-configuration-"+value.created_at_ms+".json";
    document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    setMessage("Configuration snapshot exported. Sections are independently consistent, not a cross-service transaction.");
  }
  async function restore() {
    if(!staged)return;
    const chosen=section, configuration=staged.sections[chosen];
    const applied=await decodeConfigurationBackup(await fetchConfigurationBackup());
    if(!await confirmAction("Replace the applied "+chosen+" configuration with the inspected backup section? "+(chosen==="retention"?"Restored retention limits can permanently prune occupancy/flow and explicitly limited controller-event metadata during later compaction. ":"")+"Existing drafts are retained and must be reloaded or reconciled. Datasets, labels, models and saved history are excluded."))return;
    const saved=await recoverConfiguration(chosen,configuration,applied.sections[chosen]);
    if(saved.section!==chosen || saved.physical_output_allowed!==false || saved.scope!=="single_configuration_section" || saved.saved_data_deleted!==false)throw Error("Recovery acknowledgment invalid; inspect the owning workspace before retrying.");
    setMessage(chosen+" configuration restored. Reload its owning workspace before further edits; other configuration sections were not replaced. No saved data was deleted by this recovery request.");
    onRecovered(chosen);
  }
  return <section className="panel page-stack"><h2>Configuration backup and recovery</h2>
    <p>Export runtime settings, junctions, crossings, regions, simulated signal rules and source retention policies. Camera profiles, runtime sessions, datasets, labels, models and analytics are excluded. Each section is restored separately through its existing validation and safety rules.</p>
    <button type="button" disabled={busy} onClick={()=>void task(backup)}>Export configuration backup</button>
    <label>Stage a saved backup<input type="file" accept="application/json,.json" disabled={busy} onChange={event=>{
      const file=event.currentTarget.files?.[0];event.currentTarget.value="";
      if(!file)return;
      void task(async()=>{setStaged(null);if(file.size>3*1024*1024)throw Error("Backup file exceeds 3 MiB.");const value=await decodeConfigurationBackup(JSON.parse(await file.text()));setStaged(value);setMessage("Integrity verified. No configuration applied; inspect a section before recovery.");});
    }} /></label>
    {staged && <><p>Backup recorded: {new Date(staged.backup.created_at_ms).toLocaleString()}</p><label>Section<select value={section} disabled={busy} onChange={event=>setSection(event.target.value as ConfigurationSection)}>{CONFIGURATION_SECTIONS.map(key=><option key={key}>{key}</option>)}</select></label>
      <details><summary>Inspect staged section</summary><pre>{JSON.stringify(staged.sections[section],null,2)}</pre></details>
      <button type="button" disabled={busy} onClick={()=>void task(restore)}>Recover selected section…</button><button type="button" disabled={busy} onClick={()=>setStaged(null)}>Discard staged backup</button></>}
    {busy&&<p role="status">Configuration operation in progress…</p>}{message&&<p role="status">{message}</p>}{error&&<p role="alert" className="error-message">{error}</p>}
  </section>;
}
