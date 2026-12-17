import { useState, type ReactNode } from "react";
import { API_BASE, inferredFrameUrl } from "../api";
import type { CameraStatus, Detection, DetectionFrame, Zone } from "../types";

type Props = {
  cameraStatus: CameraStatus | null;
  frame: DetectionFrame | null;
  detections: Detection[];
  zones: Zone[];
  showBoxes: boolean;
  showLabels: boolean;
  showZones: boolean;
  imageUrlOverride?: string;
  isAvailable?: boolean;
  children?: ReactNode;
};

const ZONE_REFERENCE_WIDTH = 1280;
const ZONE_REFERENCE_HEIGHT = 720;

function scaledZonePoints(zone: Zone, width: number, height: number): string {
  const scaleX = width / ZONE_REFERENCE_WIDTH;
  const scaleY = height / ZONE_REFERENCE_HEIGHT;
  return zone.polygon.map(([x, y]) => `${x * scaleX},${y * scaleY}`).join(" ");
}

function zoneVisualClass(zone: Zone): string {
  return zone.type === "counting_region" ? "live-zone-crossing" : `live-zone-${zone.type}`;
}

export function CameraDetectionView({
  cameraStatus,
  frame,
  detections,
  zones,
  showBoxes,
  showLabels,
  showZones,
  imageUrlOverride,
  isAvailable,
  children,
}: Props) {
  const [decoded,setDecoded]=useState<{url:string;width:number;height:number}|null>(null);
  const [failedImage, setFailedImage] = useState<string | null>(null);
  if (!(isAvailable ?? cameraStatus?.frame_available)) {
    return (
      <div className="live-camera-empty">
        <strong>No camera frame available</strong>
        <span>Upload a JPEG/PNG in Cameras or start simulation mode.</span>
      </div>
    );
  }

  const imageUrl = imageUrlOverride ?? (frame?.source_frame_number
    ? inferredFrameUrl(frame.source_id, frame.source_frame_number, frame.timestamp_ms)
    : `${API_BASE}/api/camera/frame?t=${cameraStatus?.frame_number ?? 0}`);
  const currentImage=decoded?.url===imageUrl?decoded:null;
  const width = frame?.image_width ?? currentImage?.width ?? cameraStatus?.resolution?.width ?? 1280;
  const height = frame?.image_height ?? currentImage?.height ?? cameraStatus?.resolution?.height ?? 720;
  const geometryMatches=Boolean(currentImage && currentImage.width===width && currentImage.height===height);
  const shouldRenderOverlay = geometryMatches && ((showZones && zones.length > 0) || (frame !== null && showBoxes));

  if (failedImage === imageUrl) return <div className="live-camera-empty" role="status">
    <strong>Camera image unavailable</strong><span>Waiting for a new frame from this source.</span>
  </div>;

  return (
    <div className="live-camera-stage" style={{ aspectRatio: `${width} / ${height}` }}>
      <img
        className="live-camera-image"
        src={imageUrl}
        alt="Current camera frame"
        onLoad={event=>{const image=event.currentTarget;if(image.currentSrc===new URL(imageUrl,document.baseURI).href && image.naturalWidth>0 && image.naturalHeight>0)setDecoded({url:imageUrl,width:image.naturalWidth,height:image.naturalHeight});}}
        onError={() => setFailedImage(imageUrl)}
      />
      {shouldRenderOverlay && (
        <svg
          className="live-detection-overlay"
          viewBox={`0 0 ${width} ${height}`}
          preserveAspectRatio="xMidYMid meet"
          aria-label="Live object detection and configured region overlay"
        >
          {showZones && zones.map((zone) => (
            <g key={zone.id} className="live-zone-group">
              {zone.type === "counting_line" && zone.polygon.length === 2 ? (
                <line
                  x1={zone.polygon[0][0] * (width / ZONE_REFERENCE_WIDTH)}
                  y1={zone.polygon[0][1] * (height / ZONE_REFERENCE_HEIGHT)}
                  x2={zone.polygon[1][0] * (width / ZONE_REFERENCE_WIDTH)}
                  y2={zone.polygon[1][1] * (height / ZONE_REFERENCE_HEIGHT)}
                  className="live-zone-polygon live-zone-crossing"
                  strokeDasharray="14 7"
                  strokeWidth={6}
                />
              ) : (
                <polygon
                  points={scaledZonePoints(zone, width, height)}
                  className={`live-zone-polygon ${zoneVisualClass(zone)}`}
                />
              )}
              {zone.polygon[0] && (
                <text
                  className="live-zone-label"
                  x={zone.polygon[0][0] * (width / ZONE_REFERENCE_WIDTH) + 8}
                  y={zone.polygon[0][1] * (height / ZONE_REFERENCE_HEIGHT) + 22}
                >
                  {zone.label}
                </text>
              )}
            </g>
          ))}

          {frame && showBoxes && detections.map((detection) => {
            const [x1, y1, x2, y2] = detection.box_xyxy;
            const labelY = Math.max(22, y1 - 8);
            const trackText = detection.track_id ? ` ${detection.track_id}` : "";
            const labelText = `${detection.class_name}${trackText} ${(detection.confidence * 100).toFixed(0)}%`;
            const labelWidth = Math.max(150, labelText.length * 8 + 18);
            return (
              <g key={detection.id}>
                <rect
                  className={`live-detection-box live-detection-${detection.class_name}`}
                  x={x1}
                  y={y1}
                  width={x2 - x1}
                  height={y2 - y1}
                />
                {showLabels && (
                  <>
                    <rect
                      className="live-detection-label-bg"
                      x={x1}
                      y={Math.max(0, labelY - 24)}
                      width={labelWidth}
                      height={26}
                      rx={5}
                    />
                    <text className="live-detection-label" x={x1 + 7} y={labelY - 5}>
                      {labelText}
                    </text>
                  </>
                )}
              </g>
            );
          })}
        </svg>
      )}
      {geometryMatches && children}
    </div>
  );
}
