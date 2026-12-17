import { apiErrorMessage } from "../lib/apiClient";
import type { PollingContext } from "../lib/pollingScope";
import { useObservationFreshness } from "../lib/useObservationFreshness";
import { useState } from "react";
import { fetchRecentLogsStrict } from "../api";
import { FunctionChecklist } from "../components/FunctionChecklist";
import { useSerialPolling } from "../lib/useSerialPolling";
import type { ApiConnectionState, RecentLog } from "../types";

type Props = {
  logs: RecentLog[];
  apiState: ApiConnectionState;
  onLogsChange: (logs: RecentLog[]) => void;
};

export function LogsPage({ logs, apiState, onLogsChange }: Props) {
  const [refreshing, setRefreshing] = useState(false);

  const [error,setError]=useState<string|null>(null);
  const [received,setReceived]=useState<number|null>(null);
  const [query,setQuery]=useState("");
  const [level,setLevel]=useState("");
  const fresh=useObservationFreshness(received,0);
  const visibleLogs=logs.filter(log=>(!level||log.level===level)&&(!query||JSON.stringify(log).toLowerCase().includes(query.toLowerCase())));

  async function refresh(context:PollingContext) {
    setRefreshing(true);
    try {
      const started=Date.now();const next=await fetchRecentLogsStrict(100,context.signal);
      if(context.isCurrent()){onLogsChange(next);setReceived(started);setError(null);}
    } finally {
      setRefreshing(false);
    }
  }

  const { runNow: refreshLogs } = useSerialPolling(refresh, 3000,{onError:reason=>{setError(apiErrorMessage(reason));setReceived(null);}});

  return (
    <div className="page-stack">
      <section className="panel">
        <div className="panel-header">
          <div>
            <h2>Backend event log</h2>
            <p className="placeholder-copy">Latest bounded in-memory backend records. Connection: {apiState.message}</p>
          </div>
          <button className="primary" onClick={() => void refreshLogs()} disabled={refreshing}>{refreshing ? "Refreshing..." : "Refresh"}</button>
        </div>
        <div className="mesh-filter-row"><label>Search message, module, code or request ID<input type="search" value={query} onChange={event=>setQuery(event.target.value)}/></label><label>Level<select value={level} onChange={event=>setLevel(event.target.value)}><option value="">All levels</option>{[...new Set(logs.map(log=>log.level))].map(value=><option key={value}>{value}</option>)}</select></label></div>
        <p role="status">{fresh?"Recent log snapshot":"Retained log snapshot; current log status unavailable or stale"} · {visibleLogs.length} displayed / {logs.length} returned</p>
        {error&&<p className="error-message" role="alert">{error}</p>}
        <div className="log-list">
          {visibleLogs.length === 0 ? <p className="placeholder-copy">No backend events are available yet.</p> : visibleLogs.map((log, index) => (
            <article className="log-row" key={`${log.timestamp}-${log.code}-${index}`}>
              <span className={`status-pill log-level-${log.level}`}>{log.level}</span>
              <code>{log.code}</code>
              <strong>{log.scope ?? "app"}</strong>
              <div>
                <p>{log.message}</p>
                <span className="small-note">{log.timestamp ?? "unknown time"}{log.request_id ? ` · request ${log.request_id}` : ""}</span>
              </div>
            </article>
          ))}
        </div>
      </section>
      <FunctionChecklist area="Debug" />
    </div>
  );
}
