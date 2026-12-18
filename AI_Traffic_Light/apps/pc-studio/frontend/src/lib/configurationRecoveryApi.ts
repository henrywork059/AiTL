import { API_BASE } from "../api";
import { requestJsonStrict } from "./apiClient";
export const CONFIGURATION_SECTIONS = ["runtime","junctions","crosswalks","zones","signal_rules","retention"] as const;
export type ConfigurationSection = typeof CONFIGURATION_SECTIONS[number];
export type ConfigurationSections = Record<ConfigurationSection,Record<string,unknown>>;
export type ConfigurationBackup = {schema_version:1; kind:"mesh_configuration_backup"; created_at_ms:number; configuration_json:string; content_sha256:string; excluded:string[]; physical_output_allowed:false};
export function fetchConfigurationBackup(signal?:AbortSignal):Promise<ConfigurationBackup> {
  return requestJsonStrict(`${API_BASE}/api/settings/configuration-backup`,{signal,cache:"no-store"});
}
export async function decodeConfigurationBackup(value:unknown):Promise<{backup:ConfigurationBackup; sections:ConfigurationSections}> {
  if (!value || typeof value!=="object" || Array.isArray(value)) throw Error("Invalid configuration backup.");
  const v=value as Partial<ConfigurationBackup>;
  if (v.schema_version!==1 || v.kind!=="mesh_configuration_backup" || v.physical_output_allowed!==false || typeof v.configuration_json!=="string" || v.configuration_json.length>2*1024*1024 || typeof v.content_sha256!=="string" || !/^[a-f0-9]{64}$/.test(v.content_sha256) || typeof v.created_at_ms!=="number" || !Number.isSafeInteger(v.created_at_ms)) throw Error("Unsupported backup schema, size or integrity manifest.");
  const bytes=new TextEncoder().encode(v.configuration_json);
  if(bytes.byteLength>2*1024*1024)throw Error("Backup exceeds 2 MiB.");
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))).map(b=>b.toString(16).padStart(2,"0")).join("");
  if(digest!==v.content_sha256)throw Error("Backup integrity check failed. Configuration was not staged.");
  const sections=JSON.parse(v.configuration_json) as ConfigurationSections;
  if(!sections || typeof sections!=="object" || Array.isArray(sections) || Object.keys(sections).length!==CONFIGURATION_SECTIONS.length || !CONFIGURATION_SECTIONS.every(k=>sections[k] && typeof sections[k]==="object" && !Array.isArray(sections[k])))throw Error("Backup section inventory is invalid.");
  return {backup:v as ConfigurationBackup,sections};
}
export function recoverConfiguration(section:ConfigurationSection, configuration:Record<string,unknown>, expected:Record<string,unknown>) {
  return requestJsonStrict<{section:ConfigurationSection; configuration:Record<string,unknown>; physical_output_allowed:false; scope:"single_configuration_section"; saved_data_deleted:false}>(`${API_BASE}/api/settings/configuration-recovery`,{
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({section,configuration,expected_configuration:expected,confirmed:true}),
  });
}
