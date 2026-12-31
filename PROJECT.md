# M.E.S.H. Core
Multi-intersection Ecosystem for Smart Harmony (路有靈犀): focused student competition invention for safe intelligent road infrastructure.

## Approved scope
- **R01.01–06**: design progressively; minimum end-to-end system; virtual-first hybrid; HK-style midblock pedestrian crossing (two opposing left-hand vehicle lanes, bidirectional perpendicular pedestrian paths); fixed-time first, demand-responsive/adaptive later.
- **R02.10**: connect standalone simulator and M.E.S.H. through observations, decisions and virtual signals.
- Legacy FE00–FE11 retired; reuse only approved compatible assets, not legacy engines or architecture.

## Active requirements (candidate 0_0_3 — pending owner PC validation)

### 0_0_1 / 0_0_2 acceptance (carried forward)
Continuous virtual movement independent of viewer; on-demand 3D scene; direct simulated observations; safe fixed-time cycle; independently validated simulator commands and safe disconnection fallback; focused behavioral tests in validation stage. `AGENTS.md` governs safety, evidence and release acceptance.

### JM01–JM04-R1 — Context-sensitive Junction Timing Dashboard (implemented in source; PC validation pending)
- **JM01–JM02**: Context-sensitive right-side dashboard preserving existing city selection, zoom/pan, focused 3D, and HP18/HP19 camera card lifecycle.
- **JM03-R2**: All seven junctions (`J01–J07`) visible simultaneously without scrolling on desktop (`flex: 1 1 0` compact rows; responsive mobile strip). Each row displays clickable junction ID, compact V01/P01 signal aspect pill, health/safety badge, current timing decision, allocated duration & remaining countdown (`tabular-nums`), and source/`PEND`/stale tag.
- **JM04-R1**: Full proportional 7-stage dual-track timing bar with moving cycle cursor on every overview row. Focused 3D view hides the other six rows and shows the expanded panel with large V01/P01 SVG signals, detailed dual vehicle/pedestrian 7-stage timeline (stage durations, active outline, moving cursor), current decision, decision basis, actual safety status (`Normal`, `Startup hold`, `Occupancy hold`, `Lockout`, `Unavailable`), pending cycle-boundary config ETA, next three transitions (using pending config after cycle boundary), traffic counts, freshness, and J01-only controller summary.
- Supersedes obsolete `HP13`/`HP14` presentation constraints (no-countdown omission and per-card manual expand toggle). `JM05` remains deferred; no adaptive control or physical actuation.
- **Acceptance**: all 7 rows visible without scrolling on desktop; live V/P aspects & flashing green match 3D; proportional bars & moving cursor glide accurately per junction; startup/occupancy-hold/lockout/stale/pending states render faithfully; focused view shows durations, basis, safety badge, and accurate next 3 transitions; selection/zoom/3D/camera lifecycle preserved.

### NT01–NT12 — Fixed-Time Controller V1 (`NT-I01–NT-I06`, `NT-I05-R1`; implemented in source, PC validation pending)
- Sequential 7-stage fixed-time state machine (`V01` veh sync, `P01` ped sync), default 30 s cycle: `vehicle_red_amber` (2 s, 1–3 s, no entry), `vehicle_green` (10 s, 10–120 s), `vehicle_amber` (2 s, 2–5 s), `all_red_to_ped` (2 s, 1–5 s), `walk` (4 s, 3–30 s), `pedestrian_flashing_green` (8 s, 3–40 s, 2 Hz 50% duty, no new entry), `all_red_to_veh` (2 s, 1–5 s).
- Startup/restart: 3.0 s `startup_all_red` clearance before stage 1; delayed ticks never skip mandatory stages; deterministic sim time for cycles, monotonic wall-clock for freshness; ped flashing validated against crossing distance & walking speed; occupancy/interlock/fault lockout (`fault_lockout` + manual reset) preserved; external commands cannot bypass startup or fault lockout.
- Independent `J01–J07` runtime state and timing configs; validated changes apply atomically at next cycle boundary; only activated configs persist locally (`config/mesh_settings.json`). Fixed-time only (no adaptive/demand/emergency/coordination/physical actuation).
- **NT-I01–NT-I04**: State machine & single aspect mapping in `core/signals.py`; `core/world.py` integration; `mesh/sim_backend.py`/`mesh/controller.py`/`mesh/contracts.py` authoritative `signal_state` (no competing modulo phase); 3D, Home cards, Observation & Control presentation sync with red+amber & 2 Hz flashing green.
- **NT-I05-R1 (`NT-I05.01–15`)**: 9th Settings tab **Signal Timing** (`mesh/signal_timing_page.py`): `J01–J07` selector, animated SVG crossing, selectable 7-stage dual-track timeline, isolated Preview (`Play`/`Pause`/`Reset`, `1×`/`2×`/`4×`), Live mode with countdown/progress, Active/Draft/Pending summaries with cycle & green allocation, range + ped clearance validation, `Apply`/`Cancel`/`Restore defaults`, cycle-boundary activation/persistence, bounded updates & timer cleanup.
- **NT-I06 acceptance**: verify 7-stage sequence & red+amber/2 Hz flashing in 3D/Home/Settings; 3 s startup clearance & fault lockout guard; `J01–J07` independence; Preview isolation & playback speeds; validation errors; Apply→pending→next-cycle activation & JSON restart persistence; Cancel/Restore defaults draft behavior; no timer leaks across tab/client disconnect.

### HP13–HP14 — Right-side junction signal cards (superseded by JM01–JM04-R1)
- Core SVG signal aspect mapping, non-live dimming, source/freshness invalidation, and overview-vs-focused card switching remain active via `JM01–JM04-R1`; countdown omission and manual per-card expand toggles are superseded.

### HP15 — Seven-junction city expansion (implemented in source)
- Expand from five to seven independent operational headless worlds (`J01–J07`): added `J06` (`West Outer Crossing`, `x=-84, y=0`, `seed=6`) and `J07` (`East Outer Crossing`, `x=84, y=0`, `seed=7`) in `mesh/sim_backend.py` and `mesh/city_config.py`.
- Enlarged city footprint ~30% (`312 × 234`, `zoom_min=0.55`) with extended outer roads and deterministic decorative buildings.
- Home, Observation and Settings expose all seven junctions dynamically; Control, HTTP source selection and safe recovery remain `J01`-only.

### HP16 — Roadside device presentation (implemented in source)
- Shared focused 3D renderer loads original MD-01-pole glTF beside both vehicle signals at J01–J07, aimed at the near-side crossing interior to avoid the adjacent signal on the central sightline (HP17); place poles between vehicle signals and crossing (Position B, x=±3.0 m, y=∓4.5 m) and verify actual sightline, coverage, orientation and scene disposal on PC. No sensing or control changes.

### HP18 — Live MD-01 camera previews (implemented in source; HP18.09 PC validation pending)
- **HP18.01 — Optical pose:** Define one reusable placement/optics contract for MD-01 A/B in the shared renderer. Preserve HP17 Position B (x=±3.0 m, y=∓4.5 m). Inspect actual glTF node transforms and aperture geometry, including local +Z forward/Y up, outer yaw, +π/2 X rotation and pavement elevation. Derive camera origin and optical direction from the aperture and mounting transform, not the pole origin or main orbit camera. Offset only enough to avoid lens self-clipping; preserve genuine external occlusion. Do not invent calibrated optics.
- **HP18.02 — Compatibility gate:** requirements.txt currently declares nicegui>=2.0.0; installed version and client scene internals are unverified. Inspect installed NiceGUI scene component and bundled Three.js revision, scene/camera/renderer access, render scheduling, resize and disposal hooks. Prefer supported extension points; isolate any version-specific adapter and guard unsupported versions. Do not change dependency versions or fork renderer without owner approval. Stop and report if safe shared-scene rendering cannot be achieved.
- **HP18.03 — Shared rendering:** Reuse the focused scene created by mesh/home_page.py and synchronized by mesh/sim_page.py. Add two fixed perspective optical cameras, rendering the same scene graph and entity/signal state as the main interactive camera. Prefer browser-side offscreen render targets or equivalent bounded shared-renderer passes with independent preview surfaces. Preserve/restore render target, viewport, scissor, clear state and other modified renderer state; do not alter main camera controls. No duplicate worlds, scene geometry, entity sync, observation requests, backend image encoding or network video transport. Keep one rendering scheduler; avoid per-frame GPU readback where practical.
- **HP18.04 — Card:** Left floating card only in focused 3D, matching existing theme and right HP13/14 card. Two stacked 16:9 previews labelled junction ID, MD-01 A/B and SIM LIVE only when fresh and actually rendered. Proposed defaults 480×270 each, max 15 FPS each, 90° horizontal FOV (convert to vertical for Three.js perspective using aspect ratio); configurable centrally, not hardware calibration. Preserve central interaction, right card, warnings and responsive layout; avoid overlapping controls/cards on narrow screens.
- **HP18.05 — Lifecycle:** Bind to existing active_3d_id, scene creation, _dispose_3d, _show_scene, page visibility and source lifecycle. At most two active preview cameras per focused workspace; no preview rendering in city overview. Cancel render work and dispose owned targets, canvases, callbacks and listeners on focus exit/switch/navigation/disconnect. Never dispose shared scene resources from preview adapter. Use generation/scene identity guards against late async callbacks. Pause when hidden; resume only after fresh frame. Main orbit/reset must not move optical cameras. Paused simulation freezes scene state consistently.
- **HP18.06 — Freshness and performance:** Reuse existing _sync_3d snapshot/source checks and 20 Hz scene synchronization; no extra polling. Clear/hide stale or unavailable previews and show explicit status; invalidate on source/world/epoch changes and avoid previous-junction frames. Do not label external observations as physical video; simulated visualization only when source has qualified scene data. Bounded preview cadence, no unbounded queues, no repeated allocation on refresh. Graceful preview failure must preserve main 3D, right card and headless simulation.
- **HP18.07 — Coverage:** Dynamically support J01–J07 using the same placement/optics and lifecycle code; no per-junction hardcoding. Retain J01-only control/HTTP scope and all safety contracts.
- **HP18.08 — Boundaries:** Simulation previews are rendered imagery, not actual camera footage or AI inference. Counts/tracking remain direct simulation data. Keep presentation interface separable from future physical stream adapter; defer physical ingestion, AI, overlays, enlargement, recording and playback.
- **HP18.09 — Owner PC acceptance:** Verify two correct optical viewpoints (aperture alignment, downward pitch, no self-clipping, genuine occlusion, crossing visibility); synchronized moving vehicles/pedestrians/signals; fixed previews while orbiting/resetting main view; all seven junctions; no stale/cross-junction frames; zoom-out/switch/hidden/resume/navigation cleanup; responsive left/right cards; bounded frame cadence and acceptable main-view responsiveness, no resource growth after repeated focus cycles. Record observed limitations and actual performance only if measured. Source review only by agent under AGENTS; no routine tests/builds/CI. Candidate remains 0_0_1 pending owner PASS.
- **Execution order:** compatibility gate → shared optical pose → minimal shared-scene preview adapter → left card/lifecycle/freshness → source/diff review → atomic app/docs publication. Owners: mesh/sim_page.py (scene/pose), mesh/home_page.py (focus/lifecycle/card), small dedicated client adapter if justified. Preserve all existing acceptance items; stop on unexpected HEAD movement or compatibility blocker. Antigravity owns implementation after this plan publication.

### HP19 — Simulated AI detection overlay (implemented in source; PC validation pending)
- Draws tight near-plane-clipped 2D axis-aligned bounding boxes and clamped class/ID labels (`Car/SUV` green, `Bus/Minibus` orange, `Truck` yellow, `Pedestrian` blue; reserved `Emergency` red, no confidence scores) synchronously onto both MD-01 preview canvases directly from simulator state (no AI inference).
- Bounded front-to-back 9-point inter-object occlusion check per camera; static mesh silhouettes are not per-pixel segmented. Modular `detectionSource` boundary (`sim_tracking` vs future `ai_camera`) in `mesh/camera_preview.js`.
- Preserves HP18 lifecycle, J01–J07 coverage, main 3D/city overview cleanliness, stale/pause/dispose clearing, and overlay error isolation. Candidate `0_0_1` remains unaccepted pending owner PC validation.

## Deferred efficiency work (after owner PASS)
- E08: Cache unchanged observation summaries using source/world identity, snapshot revision and validity; preserve freshness, reset and warning handling.
- E09: Share phase-to-aspect mapping between SVG and 3D, preserving non-live dimming and clearance semantics.
- T21: Extract HP13/HP14 card presentation only if responsibility boundaries remain clear; preserve refresh ownership and interaction behavior.

### U07 — Physical camera integration and AI detection (implemented in source; hardware/PC validation pending)
- Observation-only pipeline: ESP32-CAM HTTP MJPEG (`firmware/esp32_cam_mesh/esp32_cam_mesh.ino`, placeholder credentials, board pinout must be verified before flashing) → bounded latest-frame buffer + backoff reconnect (`mesh/physical_camera.py`) → optional lazy local YOLO detector (`MESH_YOLO_WEIGHTS`; no silent installs/downloads; `ultralytics` AGPL-3.0 / `opencv-python` Apache-2.0 **not** added to `requirements.txt`) → camera-local `IoUTracker` → `PhysicalCameraObservation` (`mesh/contracts.py`, uncalibrated metric fields explicitly unavailable) → Settings config (`mesh/settings_page.py`) + Home left camera card (`AI LIVE` / `CAMERA LIVE` / `STALE` / `DISCONNECTED` alongside `SIM TRACKING`).
- Zero AI inference on simulation feeds, zero physical actuation, zero cloud/recording, zero cross-camera matching, zero fabricated metrics/classes. Calibration (`CameraCalibration`) is placeholder-only pending physical miniature demonstration.

### UI01–UI07 — Separate local configuration window (implemented in source; PC validation pending)
- Approved decisions: `UI-D01` separate browser window (`/settings`, named `mesh-settings`); `UI-D02` discreet settings gear icon on presentation header; `UI-D03` immediate display toggles + explicit Apply/Cancel for operational changes; `UI-D04` automatic local JSON persistence (`config/mesh_settings.json`); `UI-D05` local PC only (remote access deferred).
- `UI01–UI07`: clean presentation workspace; `Ctrl+Shift+S`, gear icon and direct URL access; 8 tabs (`General`, `Intersections`, `Cameras`, `AI & Tracking`, `Controllers`, `Simulation`, `Display`, `Diagnostics`); shared runtime config restored safely on startup; no unimplemented controls or duplicate workers.

## Deferred scope (owner approval required)
- **U04**: Bounded demand-responsive policy alongside fixed-time baseline (min/max greens, pedestrian service, fairness, safe transitions).
- **U05**: Independent controller state, leases, policy config and recovery per `J01–J07`.
- **U06**: Topology-based multi-intersection coordination with local safety priority and stale-neighbour fallback.
- **U08**: Bounded durable history and comparable baseline/adaptive metrics (SQLite/CSV).
- **U09**: Competition presentation and scenario management.
- Platform deferrals: ESP32 traffic-light actuation, hardware integration, advanced 3D effects, user accounts, remote access, dynamic plugins.

## Completed history (compact; source implemented, PC validation pending)
| Group | Scope | Key owners / notes |
|---|---|---|
| C01–C03 | NiceGUI entry/lifecycle, routing, config/logging, shell/theme/controls, shared contracts | `app.py`, `mesh/config.py`, `mesh/logging_setup.py`, `mesh/registry.py`, `mesh/shell.py`, `mesh/theme.py`, `mesh/controls.py`, `mesh/contracts.py` |
| C04–C08 | Headless worlds, direct observations, J01 virtual controller/leases/interlocks, settings/health/recovery, Windows launch | `core/world.py`, `core/signals.py`, `simulator.py`, `mesh/sim_backend.py`, `mesh/obs_provider.py`, `mesh/obs_page.py`, `mesh/controller.py`, `mesh/control_page.py`, `mesh/settings_service.py`, `mesh/settings_page.py`, `requirements.txt`, `launch_windows.ps1` |
| RM01–RM07 | HK-style midblock crossing geometry (80 m road, 3.5 m lanes, 2.5 m pavements, 4 m crossing, 2 m setback, 30 km/h, 1.2 m/s), opposing left-hand traffic, bidirectional pedestrians, spatial occupancy, markings/kerbs/tactile paving, TL-01-R1 and fleet models | `core/geometry.py`, `core/fleet.py`, `mesh/model_assets.py`, `mesh/models/`, `mesh/sim_page.py` |
| HP01–HP12 | Isometric SVG city, floating cards, fixed isometric pan/zoom/focus/reset, per-object depth/occlusion, hysteresis 3D LOD, explicit source labels, selection-based refresh | `mesh/city_config.py`, `mesh/city_gestures.js`, `mesh/home_page.py` |
| E01–E07 | Cached static SVG, shared summaries, incremental DOM/SVG updates, demand-driven HTTP polling, hidden-tab suspension, unchanged suppression | `mesh/city_config.py`, `mesh/obs_provider.py`, `mesh/home_page.py` |
| U01–U03 | Livery route/fallback verification, single scene/timer ownership check, stale freshness text & immediate warning sync | `mesh/model_assets.py`, `mesh/obs_page.py`, `mesh/home_page.py` |

See Git history for detailed per-commit records. Owner PC validation required before any baseline promotion.
