export type NativeScenarioDraft = {seed:number;duration:number;density:string;geometry:string;engine:"native"|"reference";mode:string};
export function initialNativeScenarioDraft(geometry="standard"):NativeScenarioDraft {
  return {seed:42,duration:500,density:"normal",geometry,engine:"native",mode:"fixed"};
}
export function updateNativeScenarioDraft(draft:NativeScenarioDraft,patch:Partial<NativeScenarioDraft>):NativeScenarioDraft {
  const next={...draft,...patch};
  if(next.engine==="reference"&&next.geometry.startsWith("midblock"))next.geometry="standard";
  return next;
}
