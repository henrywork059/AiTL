# Core state
Branch: mesh-core
Candidate: 0_0_1 (ready for owner PC validation)
Previous: 0_0_0
Accepted baseline: none

## Current task
Next: implement approved homepage city overview HP01–HP12 in PROJECT.md as one milestone. Design approved; source implementation pending. Preserve candidate 0_0_1 and existing simulation lifecycle; no owner PASS.

C01–C08, RM01–RM07, and headless simulation lifecycle correction implemented on `mesh-core`: simulation auto-starts at app startup (`app.py`), stays independent of page visibility, stops cleanly on shutdown, and `/simulation` disables 3D rendering by default with a `Show 3D` / `Hide 3D` toggle that creates and disposes `ui.scene`, rendering timer, and graphical references on demand and on disconnect without resetting simulation state (`mesh/sim_page.py`). Candidate `0_0_1` remains unaccepted pending owner PC validation.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C08, RM01–RM07, auto-start lifecycle, on-demand 3D toggle/disposal, Windows PowerShell setup, standalone simulator `POST /command`, background controller/lease/interlock execution, 3D scene rendering/orientation/signal colors, and occupancy regressions remain unverified until owner PC validation. No external 3D asset files (TL-01-R1, vehicle, human meshes) exist in this branch; procedural NiceGUI scene primitives are used as disclosed fallback models. Owner performs PC runtime testing and confirms PASS for virtual candidate `0_0_1` acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. No owner PASS.
