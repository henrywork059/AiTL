import { SourceRetention } from "../components/SourceRetention";
import { ConfigurationRecovery } from "../components/ConfigurationRecovery";
import { apiErrorMessage } from "../lib/apiClient";
import { useEffect, useState } from "react";
import { useDraftExitGuard } from "../lib/useDraftExitGuard";
import { sameConfig } from "../lib/configComparison";
import { confirmAction, useNotifications } from "../components/Overlays";
import { API_BASE, fetchRuntimeSettingsStrict, saveRuntimeSettings } from "../api";
import { FunctionChecklist } from "../components/FunctionChecklist";
import type { ApiConnectionState, BackendHealth, RuntimeSettings } from "../types";
import "./settingsPage.css";

type Props = {
  apiState: ApiConnectionState;
  health: BackendHealth | null;
  settings: RuntimeSettings;
  onSettingsChange: (settings: RuntimeSettings) => void;
};

export function SettingsPage({ apiState, health, settings, onSettingsChange }: Props) {
  const [draft, setDraft] = useState<RuntimeSettings>(settings);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [confirmed, setConfirmed] = useState<RuntimeSettings | null>(null);
  const [previousApplied, setPreviousApplied] = useState<RuntimeSettings | null>(null);
  const [loading, setLoading] = useState(true);
  const [readConfirmed, setReadConfirmed] = useState(false);
  const [reload, setReload] = useState(0);
  useNotifications(error, message);
  const dirty = confirmed !== null && !sameConfig(draft, confirmed);
  useDraftExitGuard(dirty || saving);
  const valid = Number.isFinite(draft.default_confidence) && draft.default_confidence >= .01 && draft.default_confidence <= 1 && Number.isInteger(draft.live_poll_interval_ms) && draft.live_poll_interval_ms >= 250 && draft.live_poll_interval_ms <= 5000 && Number.isInteger(draft.training_patience) && draft.training_patience >= 1 && draft.training_patience <= 100;
  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setReadConfirmed(false);
    setError(null);
    void fetchRuntimeSettingsStrict(controller.signal).then(next => {
      if (controller.signal.aborted) return;
      setConfirmed(next);
      setReadConfirmed(true);
      setDraft(next);
      onSettingsChange(next);
    }).catch(reason => {
      if (!controller.signal.aborted) setError(apiErrorMessage(reason, "Settings unavailable."));
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false);
    });
    return () => controller.abort();
  }, [onSettingsChange, reload]);

  async function discard() {
    if (confirmed && await confirmAction("Discard the unsaved runtime settings?")) setDraft(confirmed);
  }

  async function save() {
    if (!confirmed || !readConfirmed || loading || saving || !dirty || !valid) return;
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const next = await saveRuntimeSettings(draft, confirmed);
      setPreviousApplied(confirmed);
      setDraft(next);
      setConfirmed(next);
      onSettingsChange(next);
      setMessage("Settings saved and applied.");
    } catch (nextError) {
      setError(apiErrorMessage(nextError, "Settings could not be saved."));
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="page-stack">
      <div className="two-column-grid">
        <section className="panel training-form">
          <div className="panel-header">
            <div>
              <h2>Runtime defaults</h2>
              <p className="placeholder-copy">These values are stored by the backend and reused after restart.</p>
            </div>
            <span className="status-pill status-info">persistent</span>
          </div>
          {!readConfirmed && <p role="status">{loading ? "Loading confirmed settings…" : "Settings unavailable. Any retained draft is preserved; reload before editing or saving."}</p>}
          <fieldset className="form-grid" disabled={!readConfirmed || !confirmed || loading || saving}>
            <label>Default inference confidence
              <input
                type="number"
                min={0.01}
                max={1}
                step={0.01}
                value={draft.default_confidence}
                onChange={(event) => setDraft({ ...draft, default_confidence: Number(event.target.value) })}
              />
            </label>
            <label>Camera status refresh interval (ms)
              <input
                type="number"
                min={250}
                max={5000}
                step={50}
                value={draft.live_poll_interval_ms}
                onChange={(event) => setDraft({ ...draft, live_poll_interval_ms: Number(event.target.value) })}
              />
            </label>
            <label>Training early-stop patience
              <input
                type="number"
                min={1}
                max={100}
                value={draft.training_patience}
                onChange={(event) => setDraft({ ...draft, training_patience: Number(event.target.value) })}
              />
            </label>
            <label>Backend logging level
              <select value={draft.log_level} onChange={(event) => setDraft({ ...draft, log_level: event.target.value as RuntimeSettings["log_level"] })}>
                <option value="DEBUG">DEBUG — diagnostic detail</option>
                <option value="INFO">INFO — normal operation</option>
                <option value="WARNING">WARNING — warnings and errors</option>
                <option value="ERROR">ERROR — errors only</option>
              </select>
            </label>
          </fieldset>
          <p className="small-note">Confidence affects the default detection threshold. The camera refresh interval controls status polling, not model inference speed.</p>
          <button type="button" disabled={saving || loading} onClick={async () => { if (!dirty || await confirmAction("Discard the draft and reload confirmed settings?")) setReload(n => n + 1); }}>Reload settings</button>
          <button type="button" disabled={saving || !dirty} onClick={() => void discard()}>Discard draft</button>
          <button type="button" disabled={!confirmed || !previousApplied || saving || loading} onClick={async () => { if (previousApplied && (!dirty || await confirmAction("Replace unsaved settings with the previous applied values?"))) { setDraft(previousApplied); setMessage("Previous values staged; save explicitly to restore."); setError(null); } }}>Stage previous applied values</button>
          {!valid && <p role="alert" className="warning-box">Enter values within the supported limits before saving.</p>}
          <button className="primary" type="button" onClick={() => void save()} disabled={!readConfirmed || !confirmed || saving || loading || !dirty || !valid}>{saving ? "Saving..." : "Save settings"}</button>
          {message && <p className="success-message">{message}</p>}
          {error && <p className="error-message">{error}</p>}
        </section>

        <section className="panel">
          <div className="panel-header">
            <div>
              <h2>Applied environment</h2>
              <p className="placeholder-copy">Current connection and backend values in use by this session.</p>
            </div>
            <span className="status-pill muted">local</span>
          </div>
          <div className="settings-list">
            <div><span>API base</span><code>{API_BASE}</code></div>
            <div><span>Connection</span><code>{apiState.status}</code></div>
            <div><span>Backend version</span><code>{health?.version ?? "not connected"}</code></div>
            <div><span>Safe mode</span><code>{apiState.status === "connected" && health ? String(health.safe_mode) : "Unavailable"}</code></div>
            <div><span>Inference confidence</span><code>{readConfirmed && confirmed ? `${Math.round(confirmed.default_confidence * 100)}%` : "Unavailable"}</code></div>
            <div><span>Camera refresh</span><code>{readConfirmed && confirmed ? `${confirmed.live_poll_interval_ms} ms` : "Unavailable"}</code></div>
          </div>
          <p className="small-note">The API base URL remains a Vite environment/build setting. This page changes only backend-persisted runtime defaults.</p>
        </section>
      </div>
      <section className="panel">
        <h2>Data management</h2>
        <p>Analytics retains globally bounded record counts; explicit per-source occupancy/flow limits are available below. Controller telemetry keeps its separate global capacity. Configuration backup and single-section recovery are available below. Dataset/model/history recovery requires separately saved copies.</p>
      </section>
      <SourceRetention />
      <ConfigurationRecovery onRecovered={section=>{if(section==="runtime") {setReadConfirmed(false);setMessage("Runtime settings recovered. Reload to reconcile the retained draft.");}}} />
      <FunctionChecklist area="Debug" />
    </div>
  );
}
