import type {NativeScenarioDraft} from "../lib/nativeScenarioDraft";
import {useState} from "react";
import {NativeProjectionView} from "../components/NativeProjectionView";
import "./simulationLab.css";
const views=["simulation_camera","simulation_camera_b","simulation_camera_c","simulation_camera_d"];
/** Independent native workspace; shares the same native service, not camera selection. */
export function NativeSimulationWorkspace({profile,source:initialSource,onSourceChange,scenarioDraft,onScenarioDraftChange}:{scenarioDraft?:NativeScenarioDraft;onScenarioDraftChange?:(value:NativeScenarioDraft)=>void;profile?:string;source?:string;onSourceChange?:(value:string)=>void}){
  const [source,setSource]=useState(initialSource&&views.includes(initialSource)?initialSource:views[0]);
  return <div className="native-lab-workspace">
    <div className="experiment-header"><div><h2>Isolated simulation evaluation</h2><p className="placeholder-copy">Independent synthetic simulation; interactive start/reset uses isolated default policy settings. Saved camera and legacy region coordinates remain unchanged. Comparison ZIP uses one saved signal policy copy ({profile||"active profile"}).</p></div>
      <label>Camera view <select aria-label="Evaluation camera view" value={source} onChange={e=>{setSource(e.target.value);onSourceChange?.(e.target.value);}}>{views.map((v,i)=><option key={v} value={v}>{["A","B","C","D"][i]}</option>)}</select></label></div>
    <div data-native-lab="true"><NativeProjectionView sourceId={source} standaloneOnly workspace profile={profile} scenarioDraft={scenarioDraft} onScenarioDraftChange={onScenarioDraftChange}/></div>
    <p className="placeholder-copy">Native exports report normalized stationary-approach gate measurements; cyclic midblock exports also include a separate native approach-wait estimate. Neither establishes equivalence to historical legacy blocked-motion or per-visit waits. Stop native evaluation before comparing policies. Switching views stops client playback and retires the region draft, while preserving scenario settings and the current isolated session. Explicitly stop to release the session.</p>
  </div>;
}
