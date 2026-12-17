import { createContext, useContext, useEffect, useRef, type MutableRefObject, type ReactNode } from "react";
import type { NetworkMapRenderer } from "../components/network/NetworkMapRenderer";
export type MapPose = {position:[number,number,number]; target:[number,number,number]};
export type MapRuntime = {pose:MapPose|null;instance:NetworkMapRenderer|null};
const Context=createContext<MutableRefObject<MapRuntime>|null>(null);
export function MapViewProvider({children}:{children:ReactNode}) {
  const runtime=useRef<MapRuntime>({pose:null,instance:null});
  useEffect(()=>()=>{runtime.current.instance?.dispose();runtime.current.instance=null;},[]);
  return <Context.Provider value={runtime}>{children}</Context.Provider>;
}
export function useMapRuntime() {
  const local=useRef<MapRuntime>({pose:null,instance:null});
  const shared=useContext(Context);
  useEffect(()=>()=>{if(!shared){local.current.instance?.dispose();local.current.instance=null;}},[shared]);
  return shared??local;
}
