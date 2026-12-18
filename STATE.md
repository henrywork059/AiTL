# Core state
Branch: mesh-core
Candidate: 0_0_1 (partial; not runnable end-to-end)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C07 implemented (`app.py`, `mesh/config.py`, `mesh/logging_setup.py`, `mesh/registry.py`, `mesh/theme.py`, `mesh/controls.py`, `mesh/shell.py`, `mesh/contracts.py`, `mesh/sim_backend.py`, `mesh/sim_page.py`, `mesh/obs_provider.py`, `mesh/obs_page.py`, `mesh/controller.py`, `mesh/control_page.py`, `mesh/settings_service.py`, `mesh/settings_page.py`): service/connection management, HTTP connectivity test, module health monitoring, safe recovery, and `/settings` UI. Next: C08 (module integration, resource lifecycle, Windows launch and PC acceptance preparation). Existing virtual occupancy guard and standalone local HTTP read-only observations remain preserved.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C07 runtime launch, shell layout, routing, controls, 3D scene rendering, observation provider, controller lifecycle/leases/interlocks, settings/health/recovery and contract integration remain unverified until owner PC validation; occupancy regressions remain unverified. Owner performs PC runtime testing and confirms PASS for virtual candidate acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. Guard uses point positions, not physical vehicle footprints; no physical safety claim. Simulator currently uses its own fixed-time cycle; external commands not exposed. No owner PASS.
