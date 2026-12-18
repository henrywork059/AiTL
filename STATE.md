# Core state
Branch: mesh-core
Candidate: 0_0_1 (ready for owner PC validation)
Previous: 0_0_0
Accepted baseline: none

## Current task
C01–C08 implemented on `mesh-core`: NiceGUI application shell, routing, config/logging, shared contracts, headless simulation backend with external command/expiry fallback, standalone simulator `POST /command` validation, producer-timestamped observation freshness, background controller execution independent of page visibility, settings/health/recovery, shutdown lifecycle cleanup, `requirements.txt`, and `launch_windows.ps1`. Candidate `0_0_1` implementation complete; awaiting owner PC validation.

## Validation
Implementation-first mode: test execution, builds, browser runs and routine test authoring deferred by owner. C01–C08 runtime launch, Windows PowerShell setup, standalone simulator `POST /command`, background controller/lease/interlock execution, 3D scene synchronization and occupancy regressions remain unverified until owner PC validation. Owner performs PC runtime testing and confirms PASS for virtual candidate `0_0_1` acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. Guard uses point positions, not physical vehicle footprints; no physical safety claim. No owner PASS.
