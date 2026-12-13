# M.E.S.H. — working-logic verification matrix

Status: proposed verification design only; no test execution or implementation claimed. The authoritative decisions are [WORKING_LOGIC](WORKING_LOGIC.md) (WL01–WL12) and [LOGIC_CONFLICT_AUDIT](LOGIC_CONFLICT_AUDIT.md) (ten owner-approved and eight policy-derived LC resolutions). [WORKING_LOGIC_IMPLEMENTATION_PLAN](WORKING_LOGIC_IMPLEMENTATION_PLAN.md) owns WP00–WP06 order; [ROADMAP](ROADMAP.md) owns development sequencing. The matrix maps policy to observable assertions, not a second backlog, final numerical parameters or a certified safety case.

## Test structure

For each case, freeze the simulator configuration, source/session/mode generations, clock/seed, movement conflict map, initial phase, known/unknown evidence and existing timing settings. Feed explicit time-ordered observations and record each proposed action, rejection/selection reason, active phase, protection state and committed transition. Distinguish the existing baseline result from the new-policy target. Use deterministic virtual fixtures before randomized sweeps; preserve counterexamples. Use the implementation plan's approved parameter-selection process rather than inventing thresholds.

## Policy-to-test traceability (future acceptance assertions)

| Policy | Required scenarios | Required result |
| --- | --- | --- |
| WL01 | Multiple eligible priority classes; safety conflict | Highest eligible approved tier wins; forbidden movements remain ineligible. |
| WL02 | Noisy demand, threshold boundary, phase change | Bounded adjustment only under validated rule/threshold; protected transitions retained. |
| WL03 | Slow crossing, crowd, conflicting/unknown occupancy | No conflicting release during required protection; missing detections do not prove clearance. |
| WL04 | Verified, stale, duplicate, canceled and route-mismatched requests | Fresh authorized route only, bounded local preparation, clearance and conflict checks; expiry ends eligibility. |
| WL05 | Transit preference versus overdue ordinary request | Conditional class preference cannot displace higher tiers or mandatory safety. |
| WL06 | Neighbor unavailable, simultaneous upstream releases | Conservative local authority, no double-counted receiving capacity. |
| WL07 | Forecast error, missing history, abrupt demand | Predictions remain uncertainty-qualified; safe current observations control. |
| WL08 | Blocked demand, partial service, repeated pre-emption | Bounded debt, verified service reduction, debt retained until appropriate recovery. |
| WL09 | Suspected/validated incident, contradictory clearance | Movement-specific protection, warning, recovery only with independent sufficient evidence and authorization. |
| WL10 | One source failure, multiple essential source failure | Isolate loss; safe validated fixed-time fallback with persistent warning when appropriate; otherwise maintain protection. |
| WL11 | Unsynchronized, contradictory, uncalibrated cameras | Preserve provenance, abstain on invalid fusion, never cancel credible occupancy with missing evidence. |
| WL12 | Track ID swap, expiry, crossing between cameras | Local IDs and ephemeral validated same-junction association only; no clearance from track expiry, no cross-junction identity. |

## Conflict coverage

Every LC row must have a focused positive and negative case before claiming that resolution implemented. These are target assertions; existing tests must be inspected and extended where needed.

| LC | Minimal contrasting fixture / invariant |
| --- | --- |
| 01 | Incident during active pedestrian clearance: prevent hazardous new entry; preserve required clearance. |
| 02 | Timing maximum reached with credible or unknown occupancy: protection is not overridden by the ordinary maximum. |
| 03 | Repeated verified emergency requests versus overdue demand: eligible emergency wins; each request remains bounded; debt retained. No universal starvation-free claim. |
| 04 | Two upstream nodes request the same downstream space: reservation cannot be double counted; local safety rechecked. |
| 05 | Camera A occupied, B stale/contradictory: no unsupported clearance. |
| 06 | Track expires while crossing occupancy is unknown: occupancy protection survives track retirement. |
| 07 | Emergency route handover: share only authorized route/aggregate state, not persistent identity. |
| 08 | Prediction oscillates below/above configured threshold: only validated threshold crossings permit bounded change. |
| 09 | Blocked movement's debt rises to cap: remains ineligible until safety permits release. |
| 10 | Network-loss versus sensing-loss: local fallback cannot imply missing safety evidence is sufficient. |
| 11 | Two eligible emergencies: FIFO by verified receipt with deterministic tie-break; ineligible requests cannot win. |
| 12 | Timer expires or sensor reconnects after incident: neither alone authorizes automatic recovery. |
| 13 | Observation retires between proposal and commit: revalidation rejects obsolete decision. |
| 14 | Network recommendation conflicts with eligible local obligation: local obligation and WL01 hierarchy remain controlling. |
| 15 | Partial service: proportional debt reduction from verified service, not requested service or time alone. |
| 16 | Gridlock recovery sequence conflicts with local constraints: coordinator advice is rejected locally where unsafe. |
| 17 | Essential sensing fails: safe transition to validated classic timing where admissible, persistent app warning; otherwise protection remains. |
| 18 | Configuration changes after recommendation/reservation: invalidate affected obsolete work and revalidate. |

## Existing regression starting points (not proof of coverage)

All filenames below exist in scripts/ at the reviewed tree. Inspect their assertions before reusing them.

- Safety/priority: test_signal_rules_service.py, test_v0511_crosswalk_signals.py, test_v0514_network_conflicts.py, test_v0550_signal_stale_fallback.py, test_v0551_emergency_interlocks.py.
- Identity/lifecycle: test_v0548_observation_invalidation.py, test_v0559_observation_identity.py, test_ot02_registry_runtime.py, test_tracking_motion_analytics.py.
- Emergency/network: test_v0519_emergency_evidence.py, test_network_service_request_lifecycle.py, test_network_policy_arbiter.py, test_v0522_network_disconnect.py.
- Evidence: test_decision_evidence_network_simulation.py, test_seeded_network_batch.py, test_master_evidence_export.py.

A test file's existence does not establish policy coverage, full OT qualification, real accuracy, hardware safety or deployment approval.

## Completion record

For each implemented assertion record: WL/LC ID, WP/roadmap ID, exact implementation SHA, test file and test case, expected result, observed result, evidence location, status (not run / passed / failed / blocked), and residual limitations. Any unsafe virtual movement is a failure regardless of throughput or average delay. Keep research freeze, safety and migration gates intact. Use [EVIDENCE_RECORD_TEMPLATE](EVIDENCE_RECORD_TEMPLATE.md); update the authoritative roadmap only with actual evidence.
