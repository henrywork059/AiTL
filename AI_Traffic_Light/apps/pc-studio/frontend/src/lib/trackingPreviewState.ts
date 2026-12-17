import type { ExperimentalTracking, TrackingIdentity } from "../types/experimentalTracking";

type FrameIdentity = { source_id: string; source_frame_number?: number; timestamp_ms: number; image_width: number; image_height: number };
const point = (p: number[], width: number, height: number) => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite) && p[0] >= 0 && p[0] <= width && p[1] >= 0 && p[1] <= height;
const same = (a: TrackingIdentity, b: TrackingIdentity) => ["source_id", "frame_number", "received_at_ms", "width", "height", "provenance", "session_generation", "source_epoch", "mode_generation"].every(key => a[key as keyof TrackingIdentity] === b[key as keyof TrackingIdentity]);

/** Reject an older/different source plane; never stretch cached trails onto a new frame. */
export function currentTracking(data: ExperimentalTracking | null | undefined, frame: FrameIdentity | null, source: string, model: string | null, now = Date.now()): ExperimentalTracking | null {
  if (!data?.enabled || data.state !== "current" || data.authoritative !== false || data.physical_output_allowed !== false || !frame || !model || data.source_id !== source || data.model_id !== model || frame.source_id !== source) return null;
  const o = data.observation;
  if (!o || o.source_id !== source || o.frame_number !== frame.source_frame_number || o.received_at_ms !== frame.timestamp_ms || o.width !== frame.image_width || o.height !== frame.image_height || !Number.isFinite(o.received_at_ms) || now < o.received_at_ms || now - o.received_at_ms > 5000 || o.width <= 0 || o.height <= 0) return null;
  if (!Array.isArray(data.tracks) || data.tracks.length > 256 || new Set(data.tracks.map(t => t.track_id)).size !== data.tracks.length) return null;
  if (data.tracks.some(t => !t.observation || !same(t.observation, o) || !["observed", "predicted", "missing", "expired"].includes(t.state) || !Array.isArray(t.box) || t.box.length !== 4 || !point(t.box.slice(0, 2), o.width, o.height) || !point(t.box.slice(2), o.width, o.height) || t.box[2] <= t.box[0] || t.box[3] <= t.box[1])) return null;
  return data;
}

export function validTrail(points: number[][] | undefined, width: number, height: number): number[][] {
  return Array.isArray(points) && points.length <= 64 && points.every(p => point(p, width, height)) ? points : [];
}

export function trackingNumber(value: number | null | undefined, suffix: string) {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 ? `${value.toFixed(1)} ${suffix}` : "Unavailable";
}

/** Read only geometry/time-gated, camera-local association evidence. Not persistent identity. */
export function qualifiedAssociationPairs(data: ExperimentalTracking | null, junctionId?: string) {
  const associations=data?.analytics?.associations;
  if (!data || associations?.state !== "available" || !Array.isArray(associations.pairs)) return [];
  const ids=new Set(data.tracks.filter(track=>track.state==="observed").map(track=>track.track_id));
  return associations.pairs.flatMap((value:unknown)=>{
    if (!value || typeof value!=="object") return [];
    const row=value as Record<string,unknown>;
    const {source_id,track_id,other_source_id,other_track_id,intersection_id,distance_m,uncertainty_m,state,identity_persistent}=row;
    if (source_id!==data.source_id || typeof track_id!=="string" || !ids.has(track_id) ||
      typeof other_source_id!=="string" || !other_source_id || other_source_id===source_id ||
      typeof other_track_id!=="string" || !other_track_id || typeof intersection_id!=="string" || !intersection_id ||
      (junctionId!==undefined && intersection_id!==junctionId) || state!=="geometry_time_gated" || identity_persistent!==false ||
      typeof distance_m!=="number" || !Number.isFinite(distance_m) || distance_m<0 ||
      typeof uncertainty_m!=="number" || !Number.isFinite(uncertainty_m) || uncertainty_m<0) return [];
    return [{trackId:track_id,otherSource:other_source_id,otherTrack:other_track_id,junction:intersection_id,distance:distance_m,uncertainty:uncertainty_m}];
  });
}
