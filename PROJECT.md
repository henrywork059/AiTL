# M.E.S.H. Core
Multi-intersection Ecosystem for Smart Harmony (路有靈犀): focused student competition invention for safe intelligent road infrastructure.

## Approved scope
- **R01.01–06**: design progressively; minimum end-to-end system; virtual-first hybrid; HK-style midblock pedestrian crossing (two opposing left-hand vehicle lanes, bidirectional perpendicular pedestrian paths); fixed-time first, demand-responsive/adaptive later.
- **R02.10**: connect standalone simulator and M.E.S.H. through observations, decisions and virtual signals.
- Legacy FE00–FE11 retired; reuse only approved compatible assets, not legacy engines or architecture.

## Active requirements (candidate 0_0_1 — pending owner PC validation)

### 0_0_1 acceptance
Continuous virtual movement independent of viewer; on-demand 3D scene; direct simulated observations; safe fixed-time cycle; independently validated simulator commands and safe disconnection fallback; focused behavioral tests in validation stage. `AGENTS.md` governs safety, evidence and release acceptance.

### HP13 — Right-side junction signal cards (implemented in source)
- **HP13.01**: Compact graphical vehicle (R/A/G) and pedestrian (standing/walking) SVG signals with readable labels, matching effective-phase aspect mapping; dim all lenses when non-live.
- **HP13.02**: Show ID, source, freshness, effective phase, counts, crossing occupancy and known control policy; omit countdown/progress (no authoritative phase timing exposed).
- **HP13.03**: Bind to selected-junction snapshot/summary across `J01–J07`; invalidate live indications/counts/occupancy on stale/invalid/unavailable data; preserve warnings.
- **HP13.04–05**: Presentation-only reuse of existing theme, refresh timers and unchanged-update suppression in `mesh/home_page.py`.

### HP14 — Context-sensitive focused junction cards (implemented in source)
- **HP14.01–02**: Show compact overview cards for all operational junctions; in focused 3D (existing LOD/hysteresis state), hide all other cards and show only the focused junction's expanded card.
- **HP14.03–05**: Clear previous source values immediately on switch, restore all compact cards on zoom-out/reset, suppress hidden-card DOM updates while retaining warnings, and never fabricate unsupported fields or reuse J01 decisions for `J02–J07`.

### HP15 — Seven-junction city expansion (implemented in source)
- Expand from five to seven independent operational headless worlds (`J01–J07`): added `J06` (`West Outer Crossing`, `x=-84, y=0`, `seed=6`) and `J07` (`East Outer Crossing`, `x=84, y=0`, `seed=7`) in `mesh/sim_backend.py` and `mesh/city_config.py`.
- Enlarged city footprint ~30% (`312 × 234`, `zoom_min=0.55`) with extended outer roads and deterministic decorative buildings.
- Home, Observation and Settings expose all seven junctions dynamically; Control, HTTP source selection and safe recovery remain `J01`-only.

### HP16 — Roadside device presentation (implemented in source)
- Shared focused 3D renderer loads original MD-01-pole glTF beside both vehicle signals at J01–J07, aimed at the near-side crossing interior to avoid the adjacent signal on the central sightline (HP17); place poles between vehicle signals and crossing (Position B, x=±3.0 m, y=∓4.5 m) and verify actual sightline, coverage, orientation and scene disposal on PC. No sensing or control changes.

## Deferred efficiency work (after owner PASS)
- E08: Cache unchanged observation summaries using source/world identity, snapshot revision and validity; preserve freshness, reset and warning handling.
- E09: Share phase-to-aspect mapping between SVG and 3D, preserving non-live dimming and clearance semantics.
- T21: Extract HP13/HP14 card presentation only if responsibility boundaries remain clear; preserve refresh ownership and interaction behavior.

## Deferred scope (owner approval required)
- **U04**: Bounded demand-responsive policy alongside fixed-time baseline (min/max greens, pedestrian service, fairness, safe transitions).
- **U05**: Independent controller state, leases, policy config and recovery per `J01–J07`.
- **U06**: Topology-based multi-intersection coordination with local safety priority and stale-neighbour fallback.
- **U07**: Physical camera AI ingestion, calibration, tracking and observation adapter (no AI on simulation feeds).
- **U08**: Bounded durable history and comparable baseline/adaptive metrics (SQLite/CSV).
- **U09**: Competition presentation and scenario management.
- Platform deferrals: ESP32/hardware, advanced 3D effects, user accounts, remote access, dynamic plugins.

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
