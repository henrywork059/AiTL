# Core state
Branch: mesh-core
Candidate: 0_0_1 (ready for owner PC validation)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C08, RM01–RM07, headless simulation lifecycle correction, HP01–HP12 homepage city overview, and view-dependent decorative building occlusion handling implemented on `mesh-core`: `is_building_occluding_junction` uses the existing `_iso` projection and depth order (`x + y`) to hide only decorative buildings obstructing an operational junction (`visibility:hidden` in place without repositioning, resizing, or deleting), restores visibility when not obstructing, and always renders operational junction markers above buildings (`mesh/city_config.py`). Candidate `0_0_1` remains unaccepted pending owner PC validation.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C08, RM01–RM07, auto-start lifecycle, on-demand 3D toggle/disposal, HP01–HP12 homepage SVG city/floating card/zoom-driven 3D transition, building occlusion visibility, Windows PowerShell setup, standalone simulator `POST /command`, background controller/lease/interlock execution, 3D scene rendering/orientation/signal colors, and occupancy regressions remain unverified until owner PC validation. No external 3D asset files (TL-01-R1, vehicle, human meshes) exist in this branch; procedural NiceGUI scene primitives are used as disclosed fallback models. Owner performs PC runtime testing and confirms PASS for virtual candidate `0_0_1` acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. No owner PASS.
