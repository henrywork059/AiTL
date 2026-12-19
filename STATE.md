# Core state
Branch: mesh-core
Candidate: 0_0_1 (owner PC validation pending)
Previous: 0_0_0
Accepted baseline: none

## Current status
C01–C08, RM01–RM07 and HP01–HP12 implemented with two independent headless worlds. Home shows crossings and live vehicle prisms on schematic compressed approaches, handles city gestures locally and opens the nearest junction on wheel/pinch zoom or double-click. Settings controls each local simulation. Observation, Control, HTTP selection and safe recovery target J01. Physical camera AI remains deferred.

## Next action and validation
Owner PC validation; correct reported defects in the same candidate. No owner PASS. Implementation-first: AI tests, builds, browser runs and routine test authoring deferred unless explicitly requested.

Unverified runtime checks: C01–C08 integration, Windows setup, standalone simulator POST /command, controller/leases/interlocks, occupancy regressions, RM01–RM07 road and signal rendering, headless auto-start and on-demand 3D disposal for `J01`/`J02`, homepage SVG/shared vehicle projection, depth, continuity and stale clearing/cards/wheel zoom/right-drag pan/touch pinch/zoom LOD transition and building visibility, Home focus buttons, map and camera reset, legacy redirect and independent Settings controls including seeded reset. External TL-01-R1, vehicle and human assets are absent; procedural NiceGUI primitives remain the fallback.

Separate appropriate safety validation and explicit authorization are mandatory before any controlled physical actuation; no public-road actuation.
