# Core state
Branch: mesh-core
Candidate: 0_0_1 (partial; not runnable end-to-end)
Previous: 0_0_0
Accepted baseline: none

## Current task
Complete minimum virtual crossing (PROJECT.md acceptance).
Added virtual occupancy guard and standalone local HTTP read-only observations. Next: implement explicit safe command/lease contract and controller, NiceGUI app and on-demand viewer; inspect compatible legacy assets.

## Validation
Implementation-first mode: test execution and routine test authoring deferred by owner; occupancy regressions remain unverified. Owner performs PC runtime testing and confirms PASS for virtual candidate acceptance; AI test execution requires explicit request. Separate appropriate safety validation remains mandatory before any authorized physical actuation. Guard uses point positions, not physical vehicle footprints; no physical safety claim. Simulator currently uses its own fixed-time cycle; external commands not exposed. No owner PASS.
