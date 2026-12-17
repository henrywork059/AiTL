import type { DetectionFrame } from "../types";
import type { ExperimentalTracking } from "../types/experimentalTracking";
import { validTrail } from "./trackingPreviewState";

export function validDetectionFrame(frame: DetectionFrame | null | undefined, source: string | null): frame is DetectionFrame {
  if (!frame || !source || frame.source_id !== source || !Number.isSafeInteger(frame.source_frame_number) || frame.source_frame_number! < 0 ||
    !Number.isFinite(frame.timestamp_ms) || !Number.isInteger(frame.image_width) || !Number.isInteger(frame.image_height) ||
    frame.image_width <= 0 || frame.image_height <= 0 || !Array.isArray(frame.detections)) return false;
  return frame.detections.every(d => {
    if (!Array.isArray(d.box_xyxy) || d.box_xyxy.length !== 4 || !d.box_xyxy.every(Number.isFinite) ||
      !Number.isFinite(d.confidence) || d.confidence < 0 || d.confidence > 1) return false;
    const [x1,y1,x2,y2] = d.box_xyxy;
    return x1 >= 0 && y1 >= 0 && x2 > x1 && y2 > y1 && x2 <= frame.image_width && y2 <= frame.image_height;
  });
}

export function engineeringMotion(tracking: ExperimentalTracking | null, now: number) {
  const o = tracking?.observation;
  if (!o || !Number.isFinite(now)) return [];
  return tracking!.tracks.filter(t=>t.state==="observed" || t.state==="predicted").map(track=>{
    const motion=tracking!.analytics?.tracks.find(m=>m.track_id===track.track_id);
    const observed=validTrail(motion?.trail_px,o.width,o.height);
    const candidate=motion?.prediction_px;
    const prediction=candidate?.state==="predicted" && Number.isFinite(candidate.expires_at_ms) &&
      candidate.expires_at_ms>now && Number.isFinite(candidate.horizon_ms) && candidate.horizon_ms>0 &&
      validTrail(candidate.points,o.width,o.height).length>1 ? candidate : null;
    return {trackId:track.track_id, observed, prediction};
  });
}
