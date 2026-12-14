# M.E.S.H. — Working Logic Implementation Plan (WL01–WL12)

**Status:** Planning-only consolidation of owner-approved working logic, 13 December 2026.  
**Policy authority:** [WORKING_LOGIC.md](WORKING_LOGIC.md).  
**Academic basis:** [WORKING_LOGIC_LITERATURE_REVIEW.md](WORKING_LOGIC_LITERATURE_REVIEW.md).  
**Integrated design:** [WORKING_LOGIC_DESIGN_SYNTHESIS.md](WORKING_LOGIC_DESIGN_SYNTHESIS.md).  
**Roadmap authority:** [ROADMAP.md](ROADMAP.md).  
**Scope:** WL01–WL12 only. WL13–WL15 remain deferred and are not approved by this plan.

## Consolidated conflict-resolution dependency

Apply [LC01–LC18](LOGIC_CONFLICT_AUDIT.md) alongside this plan: ten owner-approved decisions and eight policy-derived resolutions. WL01–WL12 remain controlling. Map each affected implementation package and regression to applicable LC constraints, including strict eligible emergency priority, bounded debt, local safety authority, independently verified incident recovery and safe fixed-time degradation with persistent application warning. Fixed-time fallback cannot override conflict checks, required clearance or protection where safety evidence is insufficient. No numerical parameters or runtime changes are approved here.

## 1. Purpose and authority

This document converts the twelve approved policy decisions into a dependency-aware engineering sequence and qualification plan. It is an implementation plan, not evidence that the policies are implemented, tested, certified or suitable for public-road deployment.

The exact approved policy wording remains in WORKING_LOGIC.md. If this plan and that register appear to differ, WORKING_LOGIC.md controls. Existing source code, tests, API contracts, saved data, safety gates and the current ROADMAP remain authoritative for actual runtime behaviour and release state.

**Recording or approving a working-logic policy does not authorize runtime implementation.** Each implementation package must still pass the current-HEAD audit and existing project authorization, testing, versioning and acceptance rules. This document does not authorize hardware actuation, public-road signal control, migration, release promotion, changes to main, or changes to the accepted baseline.

## 2. Approved policy register

| ID | Owner-approved policy | Implementation concern |
|---|---|---|
| WL01 | Balanced fairness | One explainable priority arbiter; preserve the approved hierarchy and deterministic eligibility checks. |
| WL02 | Hybrid adaptive timing | Ranked rules with bounded demand-severity adjustments and stability checks. |
| WL03 | Comprehensive pedestrian protection | Combine validated occupancy, calibrated movement, crowd demand, waiting and explicit assistance; unknown occupancy is not clearance. |
| WL04 | Dynamic emergency corridor | Staged preparation on explicitly authorized routes; verify requests and validate safety independently at every intersection. |
| WL05 | Context-aware class priority | Conditional public-transport preference; overdue demand outranks class preference; separate physical vehicle requirements from preferential service. |
| WL06 | Hybrid cooperative network | Independent local controllers, direct neighbour cooperation and advisory network optimization using aggregate state only. |
| WL07 | Multi-horizon adaptive prediction | Corrected forecasts from real-time observations and learned aggregate history; preserve uncertainty and local fallback. |
| WL08 | Adaptive fairness with service debt | Relative waiting urgency plus bounded movement-level debt; retain debt after partial service and recover deferred demand. |
| WL09 | Context-aware cooperative incident response | Evidence-aware hazard assessment, movement-specific protection, operator notification and network advisories. |
| WL10 | Coverage-aware graceful degradation | Isolate failed sources; continue only independently supported functions; protect movements with insufficient safety evidence. |
| WL11 | Coverage-aware multi-camera fusion | Preserve per-camera provenance; fuse only compatible, calibrated, synchronized evidence with verified physical coverage. |
| WL12 | Intersection-local intelligent tracking | Camera-local tracking first, then validated short-lived same-intersection association; distinguish observed from predicted movement. |

All numerical thresholds, scoring formulae, durations, confidence levels, calibration requirements, authentication mechanisms, retention periods and recovery parameters explicitly left unresolved in WORKING_LOGIC.md remain unresolved. Values in earlier previews are illustrative and are not implementation defaults.

## 3. Cross-cutting invariants

Every implementation package must preserve and test these invariants:

1. **Local safety authority:** Each intersection independently validates every movement and may reject a network or prediction recommendation.
2. **Conflict exclusion:** No tested state may grant conflicting movements. Preserve protected transitions, minimum/clearance requirements and safe phase changes.
3. **Pedestrian protection:** Active clearance is not interrupted. Unknown, missing, stale or contradictory occupancy evidence is never interpreted as an empty crossing.
4. **Priority integrity:** Implement the WL01 hierarchy exactly as approved. A class preference, forecast or network optimization cannot outrank overdue demand or a higher-ranked eligible request.
5. **Emergency verification:** Vehicle appearance or class alone does not establish an authorized emergency request. Reject stale, unsupported, unauthorized or unsafe requests.
6. **Receiving-road safety:** Predicted departures are not confirmed capacity. Do not release traffic into an unsafe or blocked receiving movement.
7. **Evidence provenance:** Preserve the distinction between observed, inferred, predicted, unavailable, stale and synthetic data. Record source, timestamp, model/configuration identity and uncertainty where applicable.
8. **Privacy boundary:** No facial recognition, persistent personal identity or cross-intersection object tracking. Network exchange uses aggregate traffic state and authorized route-level requests, not cross-intersection object identities.
9. **Fail-safe degradation:** Sensor, inference, prediction or network failure cannot silently authorize normal release. Continue only functions whose required evidence remains valid; preserve local safe operation.
10. **Explainability and audit:** Explain the observed context, selected priority, constraints, rejected alternatives and reason for the action. Preserve negative and inconclusive results.
11. **No uncontrolled adaptation:** Learning or forecast correction cannot modify safety rules, priority hierarchy or protected transitions.
12. **No physical authority:** All implementation and qualification in this plan is limited to software/virtual or separately authorized controlled demonstrations. No public-road actuation.

## 4. Dependency-aware implementation sequence

The sequence below is a proposed engineering order derived from the approved policies. It does not alter the numbered ROADMAP objectives or close existing migration gates.

### WP00 — Current-state and contract audit

**Covers:** all WL01–WL12.

- Inspect the current feature-branch HEAD, VERSION, relevant services, tests, CI workflows, saved-data contracts and existing decision owners.
- Map each approved policy to existing code and distinguish implemented behaviour, partial prototype, missing capability and unverified behaviour.
- Identify the single authoritative owner for each observation, decision, phase transition, network advisory and output.
- Reconcile the existing object-tracking workstream and its OT dependencies with WL11–WL12 before touching tracking code.
- Record actual baseline behaviour and reproducible gaps. Do not create parallel controllers or duplicate registries.

**Exit evidence:** source-to-policy traceability matrix, dependency map, test inventory, unresolved questions and explicit list of runtime changes proposed for separate authorization. Use [MODULE_INTEGRATION_GUIDE](MODULE_INTEGRATION_GUIDE.md) as a source-navigation aid; it does not itself establish WP00 completion.

### WP01 — Local safety and priority foundation

**Covers:** WL01, WL03.

- Consolidate or verify the authoritative local priority arbitration path without duplicating existing owners.
- Enforce incident protection, active pedestrian clearance, verified emergency priority, overdue pedestrian/vehicle demand, vehicle-class preference, network cooperation, ordinary local demand and normal timing in the approved order.
- Make pedestrian clearance depend on sufficient valid evidence; expiry of a timer alone cannot release a conflicting movement.
- Validate calibrated movement and explicit accessibility-assistance inputs only where supported and independently qualified.

**Dependencies:** WP00 and existing phase/conflict interlocks.  
**Exit evidence:** deterministic priority and conflict regressions, pedestrian-clearance cases, stale/unknown occupancy cases and explainable decision traces.

### WP02 — Sensor health and degraded operation

**Covers:** WL10; prerequisite for WL11, WL12 and WL07.

- Define per-source and per-movement evidence health, freshness, calibration, synchronization, physical coverage and failure state.
- Isolate stale, retired, corrupted or failed sources. Preserve explicit unavailable/partial/uncertain states.
- Continue an unaffected function only when its required evidence remains independently valid.
- Require fresh post-reconnection observations and staged restoration; reconnection alone does not clear protection.
- Keep local safe operation independent of network availability. Treat software fallback separately from any hardware fail-safe claim.

**Dependencies:** WP00–WP01.  
**Exit evidence:** deterministic source-loss, stale-frame, partial-coverage, network-partition and staged-recovery regressions. Unknown occupancy must never become zero occupancy.

### WP03 — Local demand, timing and fairness

**Covers:** WL02, WL05, WL08.

- Implement bounded adaptive timing inside the existing protected phase and transition constraints.
- Separate vehicle physical movement requirements (dimensions, acceleration, discharge and clearance) from preferential service.
- Allow class preference only for supported, fresh and reliable classifications with verified service context and downstream capacity.
- Implement relative waiting urgency and bounded movement-level service debt for repeated deferrals. Retain appropriate debt after partial service and recover it after higher-priority events.
- Keep overdue demand above class preference and network optimization. Use deterministic fairness-aware tie-breaking within eligible competing movements under WL01 and the LC resolutions. Do not promise starvation-free service under continuous verified emergency demand (LC03) or when safety makes a movement ineligible.

**Dependencies:** WP01–WP02 and validated local demand/wait observations.  
**Exit evidence:** matched seeded comparisons against the unchanged baseline; tests for repeated deferral, partial service, class misclassification, blocked downstream links and priority recovery. Thresholds and scoring parameters require separate validation.

### WP04 — Multi-camera interpretation and tracking

**Covers:** WL11, WL12.

Implementation order within this package is mandatory:

1. Preserve independent camera-local observations and tracking, with source generation, timestamps, model identity and per-camera coverage.
2. Establish calibration, synchronization, physical coverage and overlap maps for each relevant crossing.
3. Add coverage-aware multi-camera interpretation. Preserve disagreements; fuse only compatible evidence. Do not use arithmetic averaging as a substitute for physical interpretation.
4. Add short-lived same-intersection association only where calibrated coverage and reliable matching justify it. Use it for local deduplication and movement interpretation, not persistent identity.
5. Distinguish observed movement from predicted movement and retire tracks on invalidation, source retirement or expiry.

**Dependencies:** WP02, validated camera contracts and the existing OT workstream.  
**Exit evidence:** annotated controlled/synthetic scenarios for duplicate/missed detections, overlap, occlusion, skew, reconnect, calibration change, false association and cross-intersection boundary isolation. Tracking failure must never establish clearance.

### WP05 — Cooperative network foundation

**Covers:** WL06.

- Retain independent local controllers and safety authority.
- Exchange supported aggregate traffic state, freshness and health, not cross-intersection object identities.
- Treat network-level optimization as advisory. Local controllers validate or reject recommendations.
- Check downstream receiving capacity and prevent spillback. Predicted departures are not confirmed capacity.
- Maintain safe independent local operation when communication is lost.

**Dependencies:** WP01–WP03 and WP02 evidence-health contracts.  
**Exit evidence:** local-only versus neighbour versus hybrid advisory comparisons; tests for stale, duplicated, reordered and conflicting recommendations, blocked roads and communication loss.

### WP06 — Cooperative emergency, prediction and incident services

**Covers:** WL04, WL07, WL09.

- **WL04:** Add verified route-level emergency requests and staged corridor preparation on explicitly authorized routes. Each intersection independently checks request freshness, authorization, pedestrian clearance, incident protection, movement conflicts and receiving conditions. Vehicle classification alone is insufficient.
- **WL07:** Add real-time, short-term and medium-term forecasts using validated observations and learned aggregate historical patterns. Continuously correct forecasts while retaining uncertainty and provenance. Reject unreliable forecasts and preserve safe local fallback. Forecasts cannot alter safety rules or independently authorize movements.
- **WL09:** Add suspected/validated/unavailable evidence states, context-aware hazard assessment, movement-specific protection, operator notification and cooperative network advisories. Near-miss predictions remain advisory. Retain protection until safe recovery is independently established and authorized; recover deferred demand under WL08. No automatic emergency-service contact or inferred injury severity.

**Dependencies:** WP01–WP05 as applicable; specifically WL04 depends on WP05, WL07 on validated aggregate data and WP02, and WL09 on WP01, WP02, WP03 and WP05.  
**Exit evidence:** invalid/stale/replayed emergency requests, competing requests, route changes, forecast drift, unavailable history, near-miss-only events, incident evidence disagreement, communication loss, safe recovery authorization and WL08 recovery tests.

## 5. Qualification and evidence requirements

For each coherent implementation milestone:

- Define a reproducible baseline and compare fixed-time, local adaptive and cooperative policies where relevant.
- Record scenario configuration, code SHA, seeds, sample size, units, methods, data provenance and uncertainty.
- Use deterministic unit and integration regressions for arbitration, state transitions, lifecycle, expiry, source isolation, recovery and API compatibility.
- Use controlled virtual scenarios and fault injection before any separately authorized model-junction demonstration.
- Evaluate vehicle and pedestrian waits, queues, throughput, fairness, emergency delay, movement conflicts, spillback, prediction error/calibration, camera coverage/fusion errors, tracking continuity, latency and degraded-mode recovery as applicable.
- Report null, negative and inconclusive outcomes. Synthetic data is not field data; a successful software test is not a hardware or public-road safety qualification.
- Preserve raw evidence and decision traces sufficiently to reproduce claims without retaining unnecessary personal or trajectory data.

No universal accuracy, wait-time, throughput, latency or safety target is established by this plan. Set measurable acceptance criteria only after inspecting existing contracts and obtaining separate approval for material numerical parameters.

## 6. Open parameter and design-validation register

The following remain deliberately open and must not be silently chosen from illustrative previews:

- WL01–WL03: waiting thresholds, demand scoring, timing adjustments, clearance evidence, calibration and fault recovery.
- WL04: authentication, route authorization, lookahead, arrival estimates, request duration and competing-emergency arbitration.
- WL05: supported classes, service eligibility and weights.
- WL06: network topology, message schema, protocols, capacity estimation, expiry and coordination intervals.
- WL07: forecast horizons, algorithms, uncertainty/abstention criteria, historical-data governance and retention.
- WL08: debt formula, limits, decay, partial-service credit and recovery parameters.
- WL09: evidence criteria, incident classification/severity, protective actions, notification and recovery authorization.
- WL10: health/freshness thresholds, redundancy, coverage sufficiency, degraded timing and restoration criteria.
- WL11–WL12: camera calibration, synchronization, overlap mapping, association algorithms, confidence, track lifetime and retention.

Any parameter proposed for implementation must include rationale, units, source evidence, uncertainty, test coverage and rollback/fallback behaviour.

## 7. Repository and release controls

- Work on the authorized branch only: feature/interactive-3d-simulation.
- Inspect branch, HEAD, VERSION, relevant code, tests and CI before every implementation package. Stop if the branch advances unexpectedly.
- Preserve existing APIs, response contracts, request IDs, errors, logs, saved data and authoritative service ownership.
- For each PC runtime candidate, follow ROADMAP.md and PATCH_PLAYBOOK.md: minimal change, focused regressions, applicable validation, increment patch component Z by exactly one, commit/push to the correct branch and report exact SHA, tests and limitations.
- Documentation-only commits do not increment VERSION.
- Keep VERSION and passed_baseline at 0_6_4 unless the owner separately authorizes a valid candidate/acceptance/promotion sequence.
- Do not merge/push to main, promote a baseline, activate physical signal control, change migration defaults or consume reserved research holdouts without the required separate authorization.
- CI success is not owner PASS, Windows acceptance, hardware qualification or field validation.

## 8. Explicit exclusions and current status

- WL13–WL15 are deferred and are not part of this implementation plan.
- This plan makes no claim that WL01–WL12 are implemented or qualified. Existing prototype functions must be audited against the approved target before work begins.
- No runtime, firmware, API, schema, data, hardware or UI changes are authorized by this documentation.
- Existing ROADMAP objective counts, task statuses, UI00–UI06 authorization, OT workstream gates, research freeze, migration gates and release restrictions remain unchanged.
