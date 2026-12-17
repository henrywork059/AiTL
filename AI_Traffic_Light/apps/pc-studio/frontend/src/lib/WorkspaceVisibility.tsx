import { createContext, useContext, type ReactNode } from "react";

const Visibility = createContext(true);
export function useWorkspaceVisible() { return useContext(Visibility); }
export function WorkspaceVisibility({ active, children }: { active: boolean; children: ReactNode }) {
  return <Visibility.Provider value={active}><div hidden={!active}>{children}</div></Visibility.Provider>;
}
