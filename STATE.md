# Core state
Branch: mesh-core | Candidate: 0_0_2 | Previous: 0_0_1 | Accepted baseline: none
Status (source-implemented, not owner-validated): `C01–C08`, `RM01–RM07`, `HP01–HP19`, `E01–E07`, `U01–U03`, `U07` (obs-only), `U07-F01–F04`, `UI01–UI07`, `V01–V06`, `NT-I01–NT-I06` (`NT-I05-R1`).
Inspected: `mesh/settings_page.py` (`J01–J07`, 9 tabs); `MD-01-pole.gltf` `camera_optic` `(-0.068, 2.7337, 0.2222)`, tilt `6.29°`; NiceGUI scene `esm={'nicegui-scene': 'dist'}`, `three ^0.187.0`; `tests/test_core.py` updated for `int(CYCLE)` and `startup_active`.
Next: Owner PC & ESP32-CAM validation of `0_0_2`; approval needed for optional AI deps (`ultralytics` AGPL-3.0, `opencv-python` Apache-2.0) and ESP32-CAM pinout. `U04–U06`, `U08–U09` deferred. No PASS.
Scope: 7 headless worlds (`J01–J07`) with independent fixed-time controllers & timings; Home/Observation share sources; Settings `J01–J07` + cameras + Signal Timing; Control/HTTP/recovery `J01` only. No physical/public-road actuation.
Workflow `T01–T40` consolidated in `AGENTS.md`. Details: `PROJECT.md` and Git history.

## Pending PC acceptance
- `NT-I01–NT-I06` (`NT01–NT12`, `NT-I05.01–15`): 7-stage fixed-time sequence (30 s default), red+amber (no entry), 2 Hz ped flashing green (no new entry), 3 s startup clearance, fault lockout/manual reset, `J01–J07` independence, 3D/Home/card sync, Signal Timing tab (Preview `1×`/`2×`/`4×`, Live countdown, Active/Draft/Pending, validation, cycle-boundary Apply & JSON persistence of activated configs only, Cancel/Restore defaults, timer cleanup).
- `V01–V06`: Carbon & Orange, Lato fallback, header/gear, orange selection, `tabular-nums`, status colors.
- `UI01–UI07`: gear & `Ctrl+Shift+S` `/settings` window, 9 tabs, Apply/Cancel, immediate Display toggles, JSON persistence/fallback (`config/mesh_settings.json`).
- `U07`, `U07-F01–F04`: timer cleanup, badge ownership reset, `setSlotEnabled` pause/resume, DOM suppression, ESP32-CAM flash/`/stream`/`/status`, `CAMERA LIVE`/`AI LIVE`/`STALE`/`DISCONNECTED` vs `SIM TRACKING`, optional `MESH_YOLO_WEIGHTS`, stable IDs, shutdown, zero actuation.
- `HP18–HP19`, `HP18-F01`: `import('nicegui-scene')`, `Vector4`/`Color` restore, optical pose/occlusion, dual previews, near-plane boxes/labels, orbit independence, stale/switch clearing, `J01–J07` lifecycle, bounded perf.
- `C01–C08`, `RM01–RM07`, `E01–E07`: Windows launch, `POST /command`, leases/interlocks/occupancy, stop-line compliance, HK minibus livery, models/signals/paints, shadows/occlusion/gestures/LOD, headless startup/3D disposal, caching/suppression/polling, `MD-01-pole` Position B sightlines.
