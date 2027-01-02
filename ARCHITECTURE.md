# Core architecture
## Approved decisions
- R02.01–03: Python/NiceGUI local browser app; M.E.S.H. modular monolith; custom JS only as needed.
- R02.04: memory first; JSON configuration as needed; SQLite history and CSV exports later.
- R02.05–07: independent continuously running headless simulator; lightweight path movement, seeded scenarios, stable IDs, bounded resources. Reuse compatible existing 3D assets; NiceGUI scene first. Render/stream visual updates only while viewed; reopening preserves state. Defer nonessential optimizations.
- R02.08: local HTTP/JSON first; other transports only when justified. Bind locally.
- R02.09: exact direct simulation observations; no AI inference or virtual video processing. AI exclusively for physical camera feeds; design deferred. Shared observation contracts, presentation and control; explicit source identity, no invented confidence.

## Contracts
Separate world state, rendering and control. Simulator independently validates commands, rejects stale commands and preserves safe transitions, clearance and fallback. See AGENTS for safety rules.

## Source owners
- app.py, mesh/shell.py, mesh/theme.py, mesh/controls.py: app lifecycle/routes, shell/theme, shared controls and display-update suppression.
- core/geometry.py, core/fleet.py: shared metric road geometry and commercial vehicle dimensions/selection.
- core/signals.py: authoritative 7-stage `FixedTimeStateMachine`, `STAGE_SPECS`, `SignalTimingConfig`, `validate_timing_config()`, `signal_aspects()` (red+amber, 2 Hz flashing green), `upcoming_stages()`, startup clearance and permissions.
- core/world.py: deterministic movement, per-world `FixedTimeStateMachine`, startup/fault guards and observation snapshots with authoritative `signal_state`.
- simulator.py: standalone local HTTP observations and virtual command validation.
- mesh/model_assets.py and mesh/models/: local presentation asset selection, TL-01-R1 live aspects, converted legacy model geometry, and HP19 `detection_class` style mapping.
- mesh/sim_page.py: shared 3D road/signal/entity rendering (using `core.signals.signal_aspects()`), MD-01 Position B placement/optics contract, and HP19 `build_detection_items`; Home uses `sync_scene_entities` on demand.
- mesh/camera_preview.js: version-guarded shared-scene MD-01 A/B optical camera preview + HP19 overlay adapter (`import('nicegui-scene')`, bounded `WebGLRenderTarget`, state restore, near-plane box clipping, 9-point inter-object occlusion check, modular `sim_tracking`/`ai_camera` boundary, disposal).
- mesh/home_page.py: competition view for J01 (configured source) and J02–J07 (independent local simulations). Control targets J01. Owns JM01–JM04-R1 right dashboard (7 non-scrolling compact rows with timing bars + focused detailed timeline/basis/safety/next-3), HP18–HP19 left camera card/overlay lifecycle, UI-only frame reuse and card scheduling.
- mesh/city_config.py: static expanded city layout (`J01–J07`), projection and per-object SVG footprints.
- mesh/city_gestures.js: Home pan/zoom, scene transitions, visibility events, incremental SVG reconciliation and depth ordering.
- mesh/contracts.py: shared data contracts (incl. `signal_state` on `ObservationSnapshot`), freshness primitives, `CameraFeedState` (incl. `DELAYED`), and CH01–CH11/TM02/U07 `CameraDetection`/`PhysicalCameraObservation`/`CameraCalibration`.
- mesh/camera_intelligence.py: pure-Python CH01–CH11/TM02 pipeline (normalized `CameraZone`, `MODEL_PROFILES`, timestamp-based `CameraByteTracker`, SC01–SC06 relative speed, direction, acceleration, behavioral classification, `evaluate_zones()`, `aggregate_demand()`, and shared `render_camera_overlay_svg()`).
- mesh/camera_zone_editor.js: lightweight SVG normalized polygon zone editor on live camera images (drag polygon/vertices, add/remove vertices).
- mesh/physical_camera.py: observation-only ESP32-CAM MJPEG acquisition, bounded latest-frame buffer, per-weights cached optional YOLO detector, `CameraByteTracker` + zone evaluation, independent camera/AI health, `DELAYED`/`STALE` gating, fallback/recovery flags, and `/mesh-camera/{id}.jpg` route.
- firmware/esp32_cam_mesh/esp32_cam_mesh.ino: standalone Arduino OV2640 MJPEG `/stream` + `/status` firmware (placeholder Wi-Fi credentials; verify board variant before flashing).
- mesh/sim_backend.py: headless services (`J01–J07`), timing queue/persistence callback, startup/fault guards, manual reset, HTTP adapter and virtual command validation.
- mesh/obs_provider.py: source selection, summaries, labels (incl. red+amber, flashing green, startup/fault) and background presentation HTTP polling; only J01 follows HTTP/local mode.
- mesh/controller.py, mesh/control_page.py: virtual controller decisions (reading authoritative `signal_state`/`phase`), leases and control UI.
- mesh/obs_page.py: per-junction summaries and entities (`J01–J07`) with links back to Home.
- mesh/settings_service.py: authoritative runtime config, local JSON persistence (`config/mesh_settings.json`, incl. activated `signal_timings`, camera model profiles & CH01 `zones`), display toggles, health monitoring and J01 safe recovery.
- mesh/settings_page.py: independent `/settings` operator window (`UI02`, `UI04`, `UI06`) organized into 9 tabs (`J01–J07` simulation, `U07.01`/`CH01–CH02-R3` physical cameras & zone editor, health/recovery, **Signal Timing**). Legacy `/simulation` redirects to Home.
- mesh/signal_timing_page.py: 9th Settings tab (`NT-I05-R1`) with isolated SVG crossing preview, shared `timeline_svg()`/`compact_timeline_svg()` helpers (scoped pattern IDs, moving cursor, durations), Live mode, Active/Draft/Pending editor and cycle-boundary Apply.
- tests/test_core.py: focused core tests.
These are partial source implementations, not complete safety/control contracts.
