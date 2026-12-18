# M.E.S.H. Core — current state
Branch: mesh-core
Version: 0_0_1
Status: partial candidate; not runnable end-to-end
Previous version: 0_0_0
Accepted baseline: none

## Current objective
Minimum end-to-end virtual crossing.

## Implemented source
Deterministic path movement and fixed-time virtual phase primitives; focused unit tests and branch CI. No physical outputs.

## Next action
Validate clearance against actual crossing occupancy before exposing commands. Add standalone process, HTTP observation and command contracts, safe fallback, NiceGUI application and visibility-dependent viewer. Inspect legacy procedural asset definitions for compatible reuse.

## Validation
Tests authored; execution not verified at publication. No owner PASS. Phase permission exclusivity alone does not establish crossing occupancy safety.
