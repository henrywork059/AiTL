# Frontend migration inventory

Source baseline `1177bd1132210d7eee08ce563042bdb09eaf0812`, candidate 0_6_13, passed baseline 0_6_5. FE00 is a source inventory. No browser session, Windows runner, device or new simulation was executed. Baseline [CI 49957905017](https://github.com/henrywork059/AiTL/actions/runs/49957905017) completed successfully for that SHA, including backend/frontend, seeded-network, checks and CI01 shadow. It does not establish owner acceptance or physical operation.

## Existing route and action owners

Retain the page owners and their callbacks during migration. Navigation may group them, but an action remains with its original owner. Nested pages and controls are included below.

| Existing page | Destination | Actions and state to preserve |
| --- | --- | --- |
| dashboard | Network / Diagnostics | Refresh health, smoke and device status, navigate to devices |
| logs | Diagnostics & Safety | Inspect, filter and clear logs with request IDs |
| junction_network | Network builder | Add/remove/select/activate junctions, drag layout, assign sources and crossing edges, connect/remove links, edit profiles, save/reset |
| crosswalks | Network builder / Control setup | Add/remove crossings, assign camera pairs, edit sides and region geometry, save/reload |
| camera_settings | Devices | Save/select/delete profiles, connect/disconnect, start/stop streams, configure OV2640, preview and simulation controls |
| camera_sources | Devices | Legacy camera source access and the same connection controls |
| camera_diagnostics | Diagnostics & Safety | Run available device diagnostics, inspect evidence and errors |
| live_ai | Network / Vision, Intelligence | Select preview source, toggle boxes/labels/regions/tracking, inspect model, frame and detections |
| zone_editor | Control setup | Legacy geometry editing, undo, clear, apply and restore defaults |
| signal_timing | Control setup | Edit protected timing and reload configuration |
| live_signal_adjustments | Control setup | Edit/reload protected adjustment scenarios and inspect current application |
| traffic_logic | Control setup / Intelligence | Edit ranked scenarios and conditions, preview, apply test inputs, inspect/reset runtime and history |
| traffic_analytics | Analytics | Occupancy, tracked flow and experimental inspection, filters, CSV exports and confirmed clearing |
| simulation_lab | Research Lab | Run, select, compare, export and delete experiments; native workspace and simulation controls remain gated |
| dataset_capture | Research Lab | Capture authorized frames with source, session, quality and notes |
| dataset_review | Research Lab | Browse, annotate, undo/clear boxes, review, exclude, build datasets and confirm deletion |
| train_export | Research Lab | Configure/start training, inspect progress and open review/models |
| model_registry | Research Lab / Intelligence | Inspect, upload, load/unload, set default and confirm model deletion |

The nested `CrosswalkRegionEditor`, `CrosswalkNetworkPanel`, `NativeSimulationWorkspace`, `NetworkExperimentsPage`, `FakeJunctionDemoPage` and `SettingsPage` retain their existing owners. Inspect their entry points when exposing them. A component existing in source does not establish that its entry point is enabled.

## Data and rendering boundaries

- `junctionNetworkApi` reads the strict network overview and saves the existing network configuration. `intersection_network` owns logical positions, links and assignments. Positions are schematic. Crosswalk IDs and junction IDs are separate registries.
- `junction_network_overview` projects the shared selected source and camera status. Saved or connected cameras do not establish independent live traffic observations. Unmapped sources and unavailable observations must remain explicit.
- `camera_frames`, `remote_camera_manager` and `api.fetchCameraInference` own frame transport, selection and preview inference. Existing `LiveAiPage` and `CameraDetectionView` preserve original image geometry. Experimental tracks remain non-authoritative.
- Existing Three.js renderers and signal/vehicle meshes render simulation data. The network map may reuse visual assets without creating controllers, transport sessions or per-node WebGL contexts.
- `traffic_history` stores bounded occupancy samples with attribution. `traffic_flow` stores bounded track events and source summaries. Completed region dwell is not a universal wait measurement. `signal-rules/history` owns controller history. `decision_context` is a current projection and `decision_evidence` projects isolated experiment records. None proves physical signal feedback.
- The legacy traffic/control pipeline selects one source. Independent virtual crosswalk controllers and preview observations do not establish multi-junction physical inference. Preserve protected timing, source switching and physical-output restrictions.
- Existing configuration services own persistence. Drafts must remain local until explicit save; polling cannot overwrite them. Runtime captures, datasets, weights, outputs and configuration are excluded from source commits.

## Qualification still required

Baseline browser screenshots at 1440×1000, 1920×1080, 600×900 and 420px, keyboard/touch, reduced motion, source-switch races, Windows runner, physical bench and resource measurements remain unexecuted in this environment. Preserve mandatory CI and record exact candidate evidence when available. No owner PASS is inferred.

## Source interval reconciliation (06–06F)

All 474 extracted intervals in FE_ACTION_MIGRATION.csv now have current source references: 448 unique exact matches and 26 changed/context-resolved entries. These are line-level traces, not proof of exhaustive actions, callback reachability, state preservation or runtime parity. Historical rendered baseline remains missing. Full producer-contract reconciliation remains open.
