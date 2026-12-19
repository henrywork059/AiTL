# Core state
Branch: mesh-core
Candidate: 0_0_1 (ready for owner PC validation)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C08, RM01–RM07, headless simulation lifecycle correction, and HP01–HP12 homepage city overview implemented on `mesh-core`: configurable isometric miniature SVG city (`mesh/city_config.py`), immersive `/` workspace with fixed isometric navigation, pan/zoom/focus/reset controls, floating junction card (`J01`) with explicit source labels and distinct health colors, expandable details/module links, selection-based update timers (1 Hz overview / 5 Hz selected), critical warning banner, and hysteresis-based zoom transition reusing the existing on-demand 3D renderer (`mesh/home_page.py`, `mesh/sim_page.py`, `mesh/registry.py`). Candidate `0_0_1` remains unaccepted pending owner PC validation.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C08, RM01–RM07, auto-start lifecycle, on-demand 3D toggle/disposal, HP01–HP12 homepage SVG city/floating card/zoom-driven 3D transition, Windows PowerShell setup, standalone simulator `POST /command`, background controller/lease/interlock execution, 3D scene rendering/orientation/signal colors, and occupancy regressions remain unverified until owner PC validation. No external 3D asset files (TL-01-R1, vehicle, human meshes) exist in this branch; procedural NiceGUI scene primitives are used as disclosed fallback models. Owner performs PC runtime testing and confirms PASS for virtual candidate `0_0_1` acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. No owner PASS.
