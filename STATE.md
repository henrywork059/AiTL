# Core state
Branch: mesh-core
Candidate: 0_0_1 (partial; not runnable end-to-end)
Previous: 0_0_0
Accepted baseline: none

## Current task
Approved 24-checkpoint sequence in PROJECT.md. Next: C01–C03 (web framework, shared UI, formats), then C04–C08 module-by-module. Existing virtual occupancy guard and standalone local HTTP read-only observations are partial C04 work; preserve and reuse. No checkpoint closure claimed. Documentation-only update; implementation not started in this update.

## Validation
Implementation-first mode: test execution and routine test authoring deferred by owner; occupancy regressions remain unverified. Owner performs PC runtime testing and confirms PASS for virtual candidate acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. Guard uses point positions, not physical vehicle footprints; no physical safety claim. Simulator currently uses its own fixed-time cycle; external commands not exposed. No owner PASS.
