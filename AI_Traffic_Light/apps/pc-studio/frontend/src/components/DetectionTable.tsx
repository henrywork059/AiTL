import type { Detection } from "../types";
import { DataTable, type Column } from "./DataTable";
const columns: Column<Detection>[] = [
  { id: "id", label: "ID", value: row => row.id },
  { id: "class", label: "Class", value: row => row.class_name },
  { id: "confidence", label: "Confidence", value: row => row.confidence, render: row => `${(row.confidence * 100).toFixed(1)}%` },
  { id: "box", label: "Box xyxy", value: row => row.box_xyxy.join(", ") },
];
export function DetectionTable({ detections }: { detections: Detection[] }) {
  return <DataTable rows={detections} columns={columns} rowKey={row => String(row.id)} label="Camera detections" />;
}
