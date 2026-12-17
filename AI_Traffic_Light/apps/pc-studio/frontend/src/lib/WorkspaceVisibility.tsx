import { createContext, useContext, type ReactNode } from "react";

const Visibility = createContext(true);
export function useWorkspaceVisible() { return useContext(Visibility); }
export function WorkspaceVisibility({ active, children }: { active: boolean; children: ReactNode }) {
  const parent = useContext(Visibility);
  return <Visibility.Provider value={parent && active}><div hidden={!active}>{children}</div></Visibility.Provider>;
}
