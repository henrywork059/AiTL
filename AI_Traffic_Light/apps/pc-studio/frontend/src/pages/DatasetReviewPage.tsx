import { createRecordNavigationGate } from "../lib/recordNavigation";
import { useWorkspaceVisible } from "../lib/WorkspaceVisibility";
import { useDraftExitGuard } from "../lib/useDraftExitGuard";
import { apiErrorMessage } from "../lib/apiClient";
import { confirmAction, useNotifications } from "../components/Overlays";
import { useEffect, useMemo, useRef, useState } from "react";
import type { ChangeEvent } from "react";
import {
  buildTrainingDataset,
  captureImageUrl,
  deleteDatasetCapture,
  fetchCaptureLabels,
  fetchDatasetCapturesStrict,
  fetchTrainingDatasetStatusStrict,
  saveCaptureLabels,
} from "../api";
import { FunctionChecklist } from "../components/FunctionChecklist";
import { LabelingCanvas } from "../components/LabelingCanvas";
import { createPollingScope } from "../lib/pollingScope";
import type {
  CaptureLabelDocument,
  CaptureSummary,
  DatasetLabelBox,
  LabelClass,
  TrainingDatasetStatus,
} from "../types";
import "./datasetReview.css";

export function DatasetReviewPage({targetCaptureId,onClearTarget}:{targetCaptureId?:string|null;onClearTarget?:()=>void}={}) {
  const visible=useWorkspaceVisible();
  const resolvedTarget=useRef<string|null>(null);
  const navigationGate=useRef(createRecordNavigationGate()).current;
  const [captures, setCaptures] = useState<CaptureSummary[]>([]);
  const [classes, setClasses] = useState<LabelClass[]>([]);
  const [selectedCaptureId, setSelectedCaptureId] = useState<string | null>(null);
  const [labelDocument, setLabelDocument] = useState<CaptureLabelDocument | null>(null);
  const [labels, setLabels] = useState<DatasetLabelBox[]>([]);
  const [selectedClassId, setSelectedClassId] = useState(0);
  const [trainingDataset, setTrainingDataset] = useState<TrainingDatasetStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [building, setBuilding] = useState(false);
  const [dirty, setDirty] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [labelLoading, setLabelLoading] = useState(false);
  const [labelRevision, setLabelRevision] = useState(0);
  const [loadedLabelRevision, setLoadedLabelRevision] = useState<number | null>(null);
  const [decodedImage, setDecodedImage] = useState<{captureId: string; revision: number; width: number; height: number; url: string} | null>(null);
  const [imageError, setImageError] = useState<string | null>(null);
  const [listAvailable, setListAvailable] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  useNotifications(error, message);

  const selectedCapture = useMemo(
    () => captures.find((capture) => capture.capture_id === selectedCaptureId) ?? null,
    [captures, selectedCaptureId],
  );

  useDraftExitGuard(dirty || saving || deleting || building);
  const busy = loading || refreshing || saving || deleting || building;
  useEffect(()=>{
    if(!targetCaptureId){resolvedTarget.current=null;return;}
    if(!visible||loading||busy||!listAvailable||resolvedTarget.current===targetCaptureId)return;
    const request=navigationGate.begin();
    void (async()=>{
      const accepted=!dirty||await confirmAction("Discard unsaved labels and inspect the requested capture?");
      if(!request.isCurrent())return;
      resolvedTarget.current=targetCaptureId;
      if(!accepted){setMessage("Record navigation canceled; existing label draft retained.");return;}
      setSelectedCaptureId(captures.some(capture=>capture.capture_id===targetCaptureId)?targetCaptureId:null);
      if(dirty && selectedCaptureId===targetCaptureId)setLabelRevision(value=>value+1);
      setDirty(false);
    })();
    return request.retire;
  },[targetCaptureId,visible,loading,busy,listAvailable,dirty,captures,selectedCaptureId,navigationGate]);
  const currentDocument = loadedLabelRevision === labelRevision && selectedCapture && labelDocument?.capture_id === selectedCapture.capture_id && labelDocument.width === selectedCapture.width && labelDocument.height === selectedCapture.height ? labelDocument : null;

  const imageReady = Boolean(selectedCapture && decodedImage?.captureId === selectedCapture.capture_id && decodedImage.revision === labelRevision && decodedImage.width === selectedCapture.width && decodedImage.height === selectedCapture.height && currentDocument);

  async function refreshCaptures(preferredCaptureId?: string | null) {
    const data = await fetchDatasetCapturesStrict();
    setListAvailable(true);
    setCaptures(data.captures);
    setClasses(data.classes);
    setSelectedClassId((current) => data.classes.some((item) => item.id === current) ? current : (data.classes[0]?.id ?? 0));
    const preferred = preferredCaptureId ?? selectedCaptureId;
    const nextId = data.captures.some((item) => item.capture_id === preferred)
      ? preferred
      : targetCaptureId ? null : (data.captures[0]?.capture_id ?? null);
    if (!targetCaptureId || resolvedTarget.current === targetCaptureId) setSelectedCaptureId(nextId);
  }

  async function refreshTrainingDataset() {
    try { setTrainingDataset(await fetchTrainingDatasetStatusStrict()); }
    catch (reason) { setTrainingDataset(null); throw reason; }
  }

  async function refreshCaptureList() {
    if (busy || (dirty && listAvailable)) return;
    if (dirty && !(await confirmAction("The capture state is unverified. Discard unsaved edits and reload?"))) return;
    setRefreshing(true);
    try {
      await refreshCaptures(selectedCaptureId);
      // Invalidate the previous document and object URL before requesting the next revision.
      setLabelDocument(null);
      setLoadedLabelRevision(null);
      setDecodedImage(null);
      setImageError(null);
      setLabelRevision(value => value + 1);
      setError(null);
      // Dataset-build status is independent of the capture list and review retry.
      try { await refreshTrainingDataset(); }
      catch (reason) { setError(apiErrorMessage(reason, "Managed dataset status unavailable.")); }
    } catch (nextError) {
      setListAvailable(false);
      setError(apiErrorMessage(nextError, "Capture list could not be refreshed."));
    } finally { setRefreshing(false); }
  }

  useEffect(() => {
    async function initialLoad() {
      setLoading(true);
      try {
        await Promise.all([refreshCaptures(null), refreshTrainingDataset()]);
      } catch (nextError) {
        setError(apiErrorMessage(nextError, "Dataset review could not be loaded."));
      } finally {
        setLoading(false);
      }
    }
    void initialLoad();
  }, []);

  useEffect(() => {
    setLabelDocument(null);
    setLoadedLabelRevision(null);
    setLabels([]);
    setDirty(false);
    if (!selectedCaptureId || !selectedCapture) { setLabelLoading(false); return; }
    setLabelLoading(true);
    const scope = createPollingScope();
    setError(null);
    void fetchCaptureLabels(selectedCaptureId, scope.signal)
      .then((document) => {
        if (!scope.isCurrent()) return;
        if (document.capture_id !== selectedCaptureId) throw new Error("Label response capture identity mismatch.");
        if (document.width !== selectedCapture.width || document.height !== selectedCapture.height) throw new Error("Label response dimensions differ from capture.");
        setLabelDocument(document);
        setLoadedLabelRevision(labelRevision);
        setLabels(document.labels);
        setDirty(false);
      })
      .catch((nextError) => {
        if (!scope.isCurrent()) return;
        setError(apiErrorMessage(nextError, "Labels could not be loaded."));
      }).finally(() => { if (scope.isCurrent()) setLabelLoading(false); });
    return () => scope.retire();
  }, [selectedCaptureId, selectedCapture?.width, selectedCapture?.height, labelRevision]);

  useEffect(() => {
    setDecodedImage(null);
    setImageError(null);
    if (!selectedCaptureId || !selectedCapture || !currentDocument || !listAvailable) return;
    const scope = createPollingScope();
    let url: string | null = null;
    const captureId = selectedCaptureId;
    const width = selectedCapture.width, height = selectedCapture.height;
    async function loadImage() {
      try {
        const response = await fetch(captureImageUrl(captureId), { signal: scope.signal, cache: "no-store" });
        if (!response.ok) throw new Error("Captured image unavailable.");
        const blob = await response.blob();
        if (!/^image\/(jpeg|png|webp)$/.test(blob.type)) throw new Error("Captured image format unavailable.");
        if (!scope.isCurrent()) return;
        url = URL.createObjectURL(blob);
        const image = new Image();
        image.src = url;
        try { await image.decode(); }
        catch { throw new Error("Captured image could not be decoded."); }
        if (!scope.isCurrent()) return;
        if (image.naturalWidth !== width || image.naturalHeight !== height) throw new Error("Captured image dimensions differ from labels.");
        setDecodedImage({captureId, revision: labelRevision, width, height, url});
      } catch (reason) {
        if (scope.isCurrent()) setImageError(apiErrorMessage(reason, "Captured image could not be decoded."));
        if (url) { URL.revokeObjectURL(url); url = null; }
      }
    }
    void loadImage();
    return () => { scope.retire(); if (url) { URL.revokeObjectURL(url); url = null; } };
  }, [selectedCaptureId, selectedCapture?.width, selectedCapture?.height, Boolean(currentDocument), listAvailable, labelRevision]);

  function updateLabels(nextLabels: DatasetLabelBox[]) {
    if (!currentDocument || !imageReady || busy || labelLoading) return;
    setLabels(nextLabels);
    setDirty(true);
    setMessage(null);
  }

  async function saveLabels() {
    if (!selectedCapture || !currentDocument || !imageReady || busy || labelLoading || !listAvailable) return;
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const saved = await saveCaptureLabels(selectedCapture.capture_id, labels);
      if (saved.capture_id !== selectedCapture.capture_id || saved.width !== selectedCapture.width || saved.height !== selectedCapture.height) {
        setListAvailable(false);
        setDecodedImage(null);
        setLoadedLabelRevision(null);
        // Preserve the unsaved draft until explicit reload confirmation; no further save is allowed.
        throw new Error("Saved label identity mismatch; reload before editing.");
      }
      setLabelDocument(saved);
      setLabels(saved.labels);
      setDirty(false);
      setMessage(saved.labels.length === 0
        ? "Review saved as a negative example with zero objects."
        : `Saved ${saved.labels.length} bounding box${saved.labels.length === 1 ? "" : "es"}.`);
      await Promise.all([refreshCaptures(selectedCapture.capture_id).catch(reason => { setListAvailable(false); throw reason; }), refreshTrainingDataset()]);
    } catch (nextError) {
      setError(apiErrorMessage(nextError, "Labels could not be saved."));
    } finally {
      setSaving(false);
    }
  }

  async function deleteSelectedCapture() {
    if (!selectedCapture || !currentDocument || busy || labelLoading || !listAvailable) return;
    if (dirty && !(await confirmAction("This image has unsaved label changes. Delete the capture and discard those edits?"))) return;
    if (!(await confirmAction(`Permanently delete capture ${selectedCapture.capture_id}? The image, metadata, and saved manual labels will be removed.`))) return;
    setDeleting(true);
    setError(null);
    setMessage(null);
    try {
      const result = await deleteDatasetCapture(selectedCapture.capture_id);
      if (!result.deleted || result.capture_id !== selectedCapture.capture_id || result.session_id !== selectedCapture.session_id) {
        setListAvailable(false);
        setDecodedImage(null);
        setLoadedLabelRevision(null);
        throw new Error("Delete response capture identity mismatch; reload before editing.");
      }
      setLabelDocument(null);
      setLabels([]);
      setDirty(false);
      setTrainingDataset(result.training_dataset);
      await refreshCaptures(null).catch(reason => { setListAvailable(false); throw reason; });
      setMessage(result.training_dataset.stale
        ? `Deleted ${result.capture_id}. Rebuild the managed YOLO dataset before the next training run.`
        : `Deleted ${result.capture_id}.`);
    } catch (nextError) {
      setError(apiErrorMessage(nextError, "Captured image could not be deleted."));
    } finally {
      setDeleting(false);
    }
  }

  async function buildDataset() {
    if (busy || dirty || labelLoading || !listAvailable) return;
    setBuilding(true);
    setError(null);
    setMessage(null);
    try {
      const status = await buildTrainingDataset(0.2);
      setTrainingDataset(status);
      if (!status.ready || status.stale || status.train_count < 1 || status.val_count < 1) {
        throw new Error(status.message || "Managed dataset was not built; review eligible captures and retry.");
      }
      setMessage(`Managed dataset ready: ${status.train_count} train / ${status.val_count} validation frames.`);
    } catch (nextError) {
      setError(apiErrorMessage(nextError, "Training dataset could not be built."));
    } finally {
      setBuilding(false);
    }
  }

  return (
    <div className="page-stack">
      {targetCaptureId&&<p role="status">Requested capture: {targetCaptureId}. {listAvailable&&!captures.some(capture=>capture.capture_id===targetCaptureId)?"This exact capture was not returned; no substitute selected.":selectedCaptureId===targetCaptureId?"The exact requested capture is selected; global camera selection is unchanged.":"Requested capture is not selected. Existing edits remain retained."} <button type="button" onClick={onClearTarget}>Clear record pin</button></p>}
      <div className="dataset-review-layout">
        <aside className="panel capture-browser-panel">
          <div className="panel-header">
            <div>
              <h2>Captured images</h2>
              <p className="placeholder-copy">Select an image to review or label.</p>
            </div>
            <span className="status-pill muted">{listAvailable ? `${captures.length} saved` : "Unavailable"}</span>
          </div>
          <button onClick={() => void refreshCaptureList()} disabled={busy || (dirty && listAvailable)}>Refresh list</button>
          <div className="capture-browser-list">
            {captures.map((capture) => (
              <button
                key={capture.capture_id}
                className={`capture-browser-item ${capture.capture_id === selectedCaptureId ? "active" : ""}`}
                aria-pressed={capture.capture_id === selectedCaptureId}
                disabled={busy || !listAvailable}
                onClick={async () => {
                  if (capture.capture_id === selectedCaptureId) return;
                  const request=navigationGate.begin();
                  if (dirty && !(await confirmAction("Discard unsaved label changes and switch images?"))) {request.retire();return;}
                  if(!request.isCurrent())return;
                  request.retire();
                  setDecodedImage(null);
                  setLabelDocument(null);
                  setLoadedLabelRevision(null);
                  setLabels([]);
                  setDirty(false);
                  onClearTarget?.();
                  setSelectedCaptureId(capture.capture_id);
                  setMessage(null);
                }}
              >
                <strong>{capture.session_id}</strong>
                <span>{capture.quality_tag} · {capture.origin}</span>
                <span>{capture.labeled ? `${capture.label_count} boxes · reviewed` : "not reviewed"}</span>
              </button>
            ))}
            {!loading && listAvailable && captures.length === 0 && (
              <p className="small-note">No captures yet. Save at least two usable frames before building a train/validation dataset.</p>
            )}
          </div>
        </aside>

        <main className="panel labeling-workspace">
          <div className="panel-header">
            <div>
              <h2>Annotation workspace</h2>
              <p className="placeholder-copy">Choose a class, then drag on the saved image to draw a bounding box.</p>
            </div>
            <span className={`status-pill ${currentDocument?.reviewed ? "status-implemented" : "status-planned"}`}>
              {currentDocument?.reviewed ? "reviewed" : "not reviewed"}
            </span>
          </div>

          {selectedCapture && currentDocument && !labelLoading && listAvailable ? (
            <>
              <div className="label-toolbar">
                <label>Class
                  <select value={selectedClassId} onChange={(event: ChangeEvent<HTMLSelectElement>) => setSelectedClassId(Number(event.target.value))}>
                    {classes.map((item) => <option key={item.id} value={item.id}>{item.id}: {item.name}</option>)}
                  </select>
                </label>
                <div className="label-toolbar-actions">
                  <button onClick={() => updateLabels([])} disabled={!imageReady || labels.length === 0 || busy}>Clear boxes</button>
                  <button className="primary" onClick={() => void saveLabels()} disabled={busy || !imageReady}>{saving ? "Saving..." : "Save review"}</button>
                  <button className="danger" onClick={() => void deleteSelectedCapture()} disabled={busy}>
                    {deleting ? "Deleting..." : "Delete capture"}
                  </button>
                </div>
              </div>
              {imageReady && decodedImage ? <LabelingCanvas
                key={selectedCapture.capture_id + ":" + labelRevision}
                imageUrl={decodedImage.url}
                width={selectedCapture.width}
                height={selectedCapture.height}
                classes={classes}
                selectedClassId={selectedClassId}
                labels={labels}
                onChange={updateLabels}
                disabled={busy || labelLoading || !listAvailable}
              /> : <div className="label-empty-state" role="status">{imageError ?? "Loading captured image..."}</div>}
              <p className="small-note">
                Saving zero boxes marks this as a reviewed negative example. Deleting a capture also removes its metadata and saved labels.
              </p>
              <div className="saved-label-list">
                {labels.map((label, index) => (
                  <div key={`${label.class_id}-${index}`}>
                    <span>{index + 1}. {label.class_name} · [{label.box_xyxy.map((value) => Math.round(value)).join(", ")}]</span>
                    <button disabled={busy || !imageReady} onClick={() => updateLabels(labels.filter((_, currentIndex) => currentIndex !== index))}>Remove</button>
                  </div>
                ))}
                {labels.length === 0 && <p className="small-note">No boxes on this image.</p>}
              </div>
            </>
          ) : (
            <div className="label-empty-state">{labelLoading ? "Loading labels..." : selectedCapture ? "Labels unavailable for this capture. Select another capture or refresh the list." : "Select a captured image to begin review."}</div>
          )}
          {dirty && <p className="warning-box">This image has unsaved label changes.</p>}
          {message && <p className="success-message">{message}</p>}
          {error && <p className="error-message">{error}</p>}
        </main>
      </div>

      <section className="panel managed-dataset-panel">
        <div className="panel-header">
          <div>
            <h2>Managed YOLO dataset</h2>
            <p className="placeholder-copy">Builds the default <code>datasets/yolo/data.yaml</code> used by the training page from reviewed, eligible captures.</p>
          </div>
          <span className={`status-pill ${trainingDataset?.ready ? "status-implemented" : trainingDataset?.stale ? "status-planned" : ""}`}>
            {!trainingDataset ? "unavailable" : trainingDataset.ready ? "ready" : trainingDataset.stale ? "rebuild required" : "not built"}
          </span>
        </div>
        <div className="managed-dataset-metrics">
          <div><span>Reviewed</span><strong>{trainingDataset?.labeled_frame_count ?? "—"}</strong></div>
          <div><span>Eligible</span><strong>{trainingDataset?.eligible_frame_count ?? "—"}</strong></div>
          <div><span>Boxes</span><strong>{trainingDataset?.label_box_count ?? "—"}</strong></div>
          <div><span>Evaluation-only excluded</span><strong>{trainingDataset?.excluded_evaluation_count ?? 0}</strong></div>
          <div><span>Train / Val</span><strong>{trainingDataset?.train_count ?? "—"} / {trainingDataset?.val_count ?? "—"}</strong></div>
        </div>
        <p className="small-note">{trainingDataset?.message ?? "Checking managed dataset status..."}</p>
        <button className="primary" onClick={() => void buildDataset()} disabled={busy || dirty || labelLoading || !listAvailable || (trainingDataset?.eligible_frame_count ?? 0) < 2}>
          {building ? "Building..." : trainingDataset?.ready ? "Rebuild managed dataset" : "Build managed dataset"}
        </button>
      </section>

      <FunctionChecklist area="Dataset" />
    </div>
  );
}
