# Core state
Branch: mesh-core | Candidate: 0_0_5 (retained) | Previous: 0_0_4 | Accepted baseline: none
Active: `DU01-R2–DU03`, `DU-F01–DU-F04`, `DU-F04-R1`, `TM01-R1`, `UI-F01`, `TM02` (`TM02-I01–I07`), `V07–V09` source-implemented; retest pending.
Owner `0_0_5` record: 7 passed (7 visible no scroll, V/P signals, timing bars/countdowns/safety, J01 1-lane, stop-line compliance, ped crossing, J02–J07 unchanged), 3 failed (`DU-F01` compactness, `DU-F02` expand, `DU-F03` restore), 2 pending.
Next: Owner PC validation of `DU-F01–DU-F04`, `DU-F04-R1`, `TM01-R1`, `UI-F01`, `TM02`, `V07–V09` on `0_0_5`; approval/supply needed for optional AI deps (`ultralytics` AGPL-3.0, `opencv-python` Apache-2.0), trained `M01` weights, and ESP32-CAM pinout. `JM05`, `U04–U06`, `U08–U09` deferred. No PASS.
Workflow: T01–T50 in `AGENTS.md`. Full scope, implementation history and outstanding acceptance ledger: `PROJECT.md` (retrieve by ID). No physical/public-road actuation.
