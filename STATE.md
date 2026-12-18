# Core state
Branch: mesh-core
Candidate: 0_0_1 (partial; not runnable end-to-end)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C03 implemented (`app.py`, `mesh/config.py`, `mesh/logging_setup.py`, `mesh/registry.py`, `mesh/theme.py`, `mesh/controls.py`, `mesh/shell.py`, `mesh/contracts.py`): NiceGUI entry point, lifecycle, routing/registration, config/logging, shared application shell, navigation, theme, reusable controls, status/notifications/dialogs, responsive layout, and shared data contracts (entity/observation/source, signal/decision/command/lease, timestamps/validity/status). Next: C04 (simulation backend, safety/occupancy/communication, on-demand 3D scene and controls). Existing virtual occupancy guard and standalone local HTTP read-only observations remain preserved.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C03 runtime launch, shell layout, routing, controls, lifecycle hooks and contract integration remain unverified until owner PC validation; occupancy regressions remain unverified. Owner performs PC runtime testing and confirms PASS for virtual candidate acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. Guard uses point positions, not physical vehicle footprints; no physical safety claim. Simulator currently uses its own fixed-time cycle; external commands not exposed. No owner PASS.
