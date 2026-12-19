# Core state
Branch: mesh-core
Candidate: 0_0_1 (owner PC validation pending)
Previous: 0_0_0
Accepted baseline: none

## Current status
Implemented C01–C08, RM01–RM07, headless auto-start/on-demand 3D, HP01–HP12, decorative building occlusion (fixed isometric projection/depth; unchanged building geometry; junction markers on top), second independent simulated junction `J02` (`mesh/sim_backend.py`, `app.py`, `mesh/obs_provider.py`, `mesh/city_config.py`), and interactive homepage zoom/pan (cursor-centred wheel zoom, right-drag pan, touch pinch/pan, reset view, dual `J01`/`J02` floating cards, routed 3D LOD transitions; no cooperative signal control) in `mesh/home_page.py`. Shared 3D entity synchronization and camera reset reused by both pages. Map gestures and native live 3D wheel/pan isolated; camera-distance-based zoom-out returns home to city. See PROJECT.md and Git history for scope and details.

## Next action and validation
Owner PC validation; correct reported defects in the same candidate. No owner PASS. Implementation-first: AI tests, builds, browser runs and routine test authoring deferred unless explicitly requested.

Unverified runtime checks: C01–C08 integration, Windows setup, standalone simulator POST /command, controller/leases/interlocks, occupancy regressions, RM01–RM07 road and signal rendering, headless auto-start and on-demand 3D disposal for `J01`/`J02`, homepage SVG/cards/wheel zoom/right-drag pan/touch pinch/zoom LOD transition and building visibility, native 3D wheel/pan and camera reset on both pages. External TL-01-R1, vehicle and human assets are absent; procedural NiceGUI primitives remain the fallback.

Separate appropriate safety validation and explicit authorization are mandatory before any controlled physical actuation; no public-road actuation.
