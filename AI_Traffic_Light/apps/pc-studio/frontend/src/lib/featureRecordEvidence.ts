import { API_BASE } from "../api";
import { requestJsonStrict } from "./apiClient";
import { featureRecordEndpoint, qualifyFeatureRecord, type FeatureRecordEvidence } from "./featureRecordContracts";
export { recordEvidenceFeature } from "./featureRecordContracts";
export async function readFeatureRecordEvidence(feature:string, signal:AbortSignal):Promise<FeatureRecordEvidence> {
  const endpoint=featureRecordEndpoint(feature);if(!endpoint)throw Error("No feature-specific producer contract.");
  return qualifyFeatureRecord(feature,await requestJsonStrict(API_BASE+endpoint,{signal,cache:"no-store"}));
}
