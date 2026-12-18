# Core state
Branch: mesh-core
Candidate: 0_0_1 (ready for owner PC validation)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C08 and RM01–RM07 implemented on `mesh-core`: shared metric road geometry (`core/geometry.py`, 80 m road, 3.5 m lanes, 2.5 m pavements, 4 m crossing, 2 m setback, 30 km/h vehicles, 1.2 m/s pedestrians), opposing left-hand vehicle paths and bidirectional perpendicular pedestrian paths (`core/world.py`), direction-specific stop lines, footprint-aware conflict-zone occupancy and length-aware spacing (`core/world.py`, `mesh/obs_provider.py`), spatial fields in `EntityState`/`snapshot_from_dict`, and `/simulation` 3D scene with centre line, zebra crossing, stop lines, pavements, kerbs, dropped kerbs, tactile paving, oriented signal models synced to effective phase, and authoritative pose/heading sync (`mesh/sim_page.py`). Candidate `0_0_1` remains unaccepted pending owner PC validation.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C08 and RM01–RM07 runtime launch, Windows PowerShell setup, standalone simulator `POST /command`, background controller/lease/interlock execution, 3D scene rendering/orientation/signal colors, and occupancy regressions remain unverified until owner PC validation. No external 3D asset files (TL-01-R1, vehicle, human meshes) exist in this branch; procedural NiceGUI scene primitives are used as disclosed fallback models. Owner performs PC runtime testing and confirms PASS for virtual candidate `0_0_1` acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. No owner PASS.
