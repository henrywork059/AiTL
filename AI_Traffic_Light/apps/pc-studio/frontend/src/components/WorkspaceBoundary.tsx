import { Component, type ErrorInfo, type ReactNode } from "react";
import { confirmAction } from "./Overlays";
import { apiErrorMessage } from "../lib/apiClient";
import { logError } from "../lib/logger";
import { FrontendErrorCodes } from "../lib/errorCodes";

/** One failed workspace must not remove global safety state or other drafts. */
export class WorkspaceBoundary extends Component<{children:ReactNode;workspace:string;onNetwork:()=>void},{error:Error|null}> {
  state:{error:Error|null}={error:null};
  static getDerivedStateFromError(error:Error) {return {error};}
  componentDidCatch(error:Error,info:ErrorInfo) {
    logError("workspace",FrontendErrorCodes.RENDER_FAILED,error,{workspace:this.props.workspace,component:info.componentStack});
  }
  render() {
    if(!this.state.error)return this.props.children;
    return <section className="panel page-stack" role="alert"><h2>Workspace unavailable</h2><p>{apiErrorMessage(this.state.error)}</p><p>Other workspaces and saved data remain available. Unsaved state in the failed view may have been lost. This error does not establish controller or hardware status.</p>
      <button type="button" onClick={this.props.onNetwork}>Open Network</button><button type="button" onClick={async()=>{if(await confirmAction("Reopen this failed view? Unsaved state in this view may be lost; other workspaces will remain mounted."))this.setState({error:null});}}>Reopen failed view…</button>
    </section>;
  }
}
