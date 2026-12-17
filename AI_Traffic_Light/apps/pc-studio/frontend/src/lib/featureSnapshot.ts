import type { InspectionSelection } from "./inspectionSelection";
/** A retained browser-session snapshot, never an assertion of current state. */
export type FeatureSnapshot={feature:string; checkedAt:number; identity:string; classification:string; description:string; record:Record<string,unknown>; selection?:InspectionSelection};
