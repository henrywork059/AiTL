# M.E.S.H. — Logic conflict audit and consolidated resolutions

**Recorded:** 13 December 2026  
**Status:** Owner-approved decisions LC03, LC04, LC08, LC09, LC11, LC12, LC14, LC15, LC16 and LC17; policy-derived resolutions LC01, LC02, LC05, LC06, LC07, LC10, LC13 and LC18.  
**Authority:** Supplements `WORKING_LOGIC.md`, `WORKING_LOGIC_DESIGN_SYNTHESIS.md`, `WORKING_LOGIC_IMPLEMENTATION_PLAN.md` and `ROADMAP.md`. WL01–WL12 remain controlling policy. If this audit conflicts with WL01–WL12, the approved working-logic register controls. Existing source, tests, contracts and release gates continue to define actual runtime behaviour.

**Scope:** Documentation and design consistency only. This record does not assert implementation, qualification, certification, field efficacy or public-road suitability. No runtime, firmware, API, schema, saved-data, UI, hardware or physical-output change is authorized. VERSION and passed_baseline remain `0_6_5`.

## 1. Ten owner-approved decisions

| ID | Conflict | Approved resolution | Compatibility condition |
|---|---|---|---|
| LC03 | Repeated emergency priority vs starvation prevention | **Option A — Strict emergency priority.** Every eligible, verified emergency request outranks overdue ordinary demand. | Each request remains bounded by WL04 validity, authorization, freshness, cancellation, expiry and passage rules. Strict priority does not mean an unbounded green hold. WL08 debt is retained and ordinary demand is recovered whenever no higher-priority eligible request prevents it. Starvation-free service cannot be guaranteed under continuous emergency demand. |
| LC04 | Simultaneous upstream release into shared downstream capacity | **Option C — Hybrid cooperative capacity reservation.** Use shared, short-lived capacity reservations to avoid double-counting receiving space. | Reservations are commitments/coordination evidence, not green grants. Each local controller independently checks current occupancy, uncertainty, movement conflicts and safe transitions. Stale or unavailable coordination invokes conservative local behaviour; predicted departures are not confirmed capacity. |
| LC08 | Prediction instability vs adaptive timing | **Option B — Threshold-based adjustment.** Change ordinary timing only when a validated demand/prediction change crosses an approved threshold. | Thresholds, hysteresis if later required, update cadence and bounds remain unselected numerical parameters. Fresh observations, WL01 eligibility, phase minima, clearance and conflict interlocks remain controlling. Predictions cannot independently authorize movement. |
| LC09 | Service debt vs blocked movements | **Option B — Bounded debt accumulation.** Continue accumulating movement-level debt during blockage, up to a validated cap. | Blocked movements remain ineligible. Debt does not establish receiving capacity or authorize release. Record unresolved delay; reassess eligibility when blockage clears. |
| LC11 | Competing emergency vehicles | **Option A — First come, first served.** Order simultaneously eligible verified emergency requests by verified request-receipt time. | Use a deterministic tie-break for indistinguishable timestamps. Validate authenticity, authorization, freshness, route and cancellation under WL04. No request overrides incident protection, active pedestrian clearance, local conflicts or receiving-road safety. |
| LC12 | Incident recovery authority | **Option A — Automatic verified recovery.** Permit automatic recovery when independent evidence establishes safe recovery and the applicable pre-authorized recovery policy allows it. | This does not override WL09's requirement for independently established safe recovery and appropriate authorization. A timer, disappearance of detections, sensor reconnection or a single operator action is not proof of clearance. Serious, uncertain or non-pre-authorized cases remain protected pending authorized intervention. |
| LC14 | Local vs network timing requests | **Option A — Local-first control.** Local eligible obligations are evaluated first; network timing recommendations are considered only where they do not displace those obligations. | Local-first is subordinate to the complete WL01 hierarchy, not a new priority tier. Network recommendations remain advisory and cannot override local safety authority, verified emergency priority, pedestrian clearance or receiving capacity. |
| LC15 | Partial service debt reduction | **Option A — Proportional reduction.** Reduce the relevant movement's debt in proportion to verified service actually delivered against the eligible waiting demand represented by the debt calculation. | A green indication alone is not service. Count only validated departures/service; retain debt for unserved demand. Define denominator, snapshot, treatment of arrivals during service and measurement error during later parameter validation. |
| LC16 | Network gridlock prevention and recovery | **Option B — Centralized gridlock recovery coordination.** A network coordinator determines and communicates a recovery sequence using validated network state. | Coordinator is not a signal authority. Each intersection independently accepts, modifies or rejects recommendations and applies local-first control (LC14), WL01 and all safety interlocks. On coordinator/communications failure, use safe local operation; do not assume capacity or clearance. |
| LC17 | Multiple sensor failure | **Custom — Classic fixed-time fallback with persistent application failure warning.** On essential sensor failure, switch safely from AI-adaptive operation to the configured, validated classic fixed-time plan where that plan remains safe. Show a persistent warning identifying affected intersection/source(s) and current fallback mode. | Fixed-time fallback does not establish occupancy clearance or downstream capacity. If safety cannot be established for an affected movement, retain the applicable protective restriction rather than blindly running a conflicting release. Reconnected sensors require health, freshness, calibration and coverage validation before AI functions resume. Warning remains until the fault is resolved and restoration is verified. |

## 2. Eight policy-derived resolutions

These are interpretations of existing approved WL01–WL12 requirements, not additional owner-selected priority policies.

| ID | Conflict | Resolution derived from approved policies |
|---|---|---|
| LC01 | Incident protection vs active pedestrian clearance | Prevent additional hazardous entry and apply movement-specific incident protection while preserving required clearance for pedestrians already crossing. Incident handling must use safe transitions; incident priority never withdraws mandatory pedestrian protection. |
| LC02 | Ordinary timing limits vs crossing occupancy | Ordinary maximum phase/cycle limits cannot terminate required pedestrian protection. Unknown, stale or contradictory occupancy is not clearance. Retain conflicting-movement protection and enter the validated protected fault/recovery path when clearance cannot be established. |
| LC05 | Contradictory camera observations | Preserve per-source provenance and disagreement. Apply WL10–WL11 coverage, calibration, synchronization and freshness requirements. Credible occupancy evidence cannot be cancelled by an unsupported empty observation; abstain/protect when evidence is insufficient. |
| LC06 | Track expiry vs physical occupancy | Track retirement/expiry is a data-lifecycle event, not a physical-clearance event. Maintain occupancy/protection state independently; tracking failure cannot establish clearance. |
| LC07 | Emergency corridor vs privacy boundary | Coordinate through authorized route-level emergency requests and aggregate intersection state. Do not share persistent vehicle/person identities or perform cross-intersection object tracking. Validate emergency requests locally at each intersection. |
| LC10 | Local fallback vs insufficient sensing | Distinguish network-loss fallback from sensor-loss fallback. Use classic timing only where the configured plan and remaining evidence satisfy applicable safety requirements. Otherwise retain movement-specific protective restrictions. Loss of network or sensing never proves clearance or receiving capacity. |
| LC13 | Stale observations between decision and execution | Revalidate safety-critical source generation, retirement/freshness tokens, occupancy, conflict state, configuration and receiving capacity immediately before publishing/executing an action. If the decision basis changed or cannot be revalidated, reject/retire the decision and remain protected. |
| LC18 | Configuration change vs obsolete decisions | Version decisions and reservations against the configuration/model/source generation on which they were based. On material configuration change, invalidate affected pending recommendations, predictions, reservations and permissions; reconcile already committed movements safely. Recompute only from fresh validated evidence. |

## 3. Unified decision and execution contract

The following is the consolidated design interpretation, not a claim about current code.

1. **Evidence qualification:** Identify source, timestamp, generation, health, calibration, coverage, provenance and uncertainty. Distinguish observed, inferred, predicted, stale, unavailable and synthetic information.
2. **Safety-state evaluation:** Apply incident protection, pedestrian occupancy/clearance, movement conflict interlocks, downstream receiving conditions and protected transition requirements. Unknown is not clear.
3. **Movement eligibility:** Remove actions that fail safety, freshness, authorization, phase, capacity or configuration checks. No priority score can make an ineligible movement eligible.
4. **Priority arbitration:** Apply the exact WL01 hierarchy among eligible requests. LC03 strict emergency priority and LC11 FIFO resolve emergency-request selection within the emergency tier; neither changes the hierarchy.
5. **Local timing decision:** Apply LC14 local-first authority. LC08 threshold-based timing changes operate only within the selected eligible local policy and protected bounds.
6. **Network coordination:** Use LC04 reservations and LC16 centralized gridlock recovery as coordination inputs. They remain advisory/commitment mechanisms, never movement grants or overrides of local authority.
7. **Final pre-execution validation:** Revalidate the evidence and configuration basis (LC13/LC18), safety interlocks, reservations and capacity. Reject stale or obsolete decisions.
8. **Execution and accounting:** Record actual verified service, not merely displayed green time. Apply LC15 proportional debt reduction to verified service and LC09 bounded accumulation to deferred/blocked movements.
9. **Fault and recovery:** Apply LC17 classic fixed-time fallback with persistent warning when valid; otherwise retain protective restrictions. Restore AI/network functions only after validated staged recovery. Apply LC12 automatic incident recovery only under independently verified, pre-authorized conditions.

## 4. Cross-decision consistency findings and limits

### 4.1 Strict emergency priority and fairness
LC03 is intentionally strict and therefore does not guarantee a maximum ordinary wait or starvation-free operation during continuous eligible emergency demand. WL08 service debt records deferred demand and supports recovery when safe opportunities exist; it cannot outrank emergency priority.

### 4.2 Emergency FIFO and WL04 corridor preparation
LC11 FIFO selects among simultaneously eligible emergency requests by verified receipt time. WL04 still governs request authentication, route authorization, freshness, bounded validity and staged corridor preparation. Corridor preparation is advisory and each intersection validates locally.

### 4.3 Centralized gridlock recovery and local-first authority
LC16 centralizes recovery-sequence coordination only. LC14 and WL06 preserve local decision authority. The coordinator cannot compel an unsafe release, bypass the WL01 hierarchy, or allocate capacity that is not independently validated.

### 4.4 Automatic incident recovery
LC12 does not authorize recovery merely because sensors report no detection or a timer expires. WL09 controls evidence sufficiency, safe recovery and applicable authorization. Automatic recovery is limited to cases whose evidence criteria and authority have been validated and pre-authorized.

### 4.5 Classic fixed-time fallback
LC17 defines the ordinary sensor-failure fallback and user-visible warning. It does not displace WL03, WL09 or WL10. Where fixed-time operation cannot establish required safety conditions, affected movements remain protected; fallback is not permission to run blindly.

### 4.6 Capacity reservations
LC04 reservations prevent competing upstream controllers from independently consuming the same estimated capacity. They require lifecycle handling for issue, expiry, cancellation, consumption, duplicate/reordered messages, communication loss and configuration changes. A reservation is not proof that a road remains clear at execution time.

### 4.7 Timing thresholds and fairness debt
LC08 only gates ordinary adaptive timing changes. It does not suppress emergency, incident or pedestrian safety handling. LC09 debt remains bounded during blockage; LC15 removes debt only for verified service. Formulae and parameters remain open.

### 4.8 No implicit parameter approval
All thresholds, timers, capacities, margins, debt caps, recovery windows, FIFO tie-break details, sensor-health criteria and warning-clear rules remain subject to separate evidence-based engineering validation. No illustrative value becomes a runtime default by appearing in this record.

## 5. Mandatory invariants

All WL01–WL12 mandatory constraints remain in force, including:

- No conflicting movement permissions.
- No interruption of required pedestrian clearance.
- No assumption that unknown, stale, missing or contradictory occupancy means clear.
- No release into an unsafe, blocked or unverified receiving road.
- Independent local safety authority at every intersection.
- No network, prediction, fairness or emergency recommendation can override local safety interlocks.
- No persistent personal identity or cross-intersection object tracking.
- No uncontrolled learning or forecast process can modify safety rules, priority hierarchy or protected transitions.
- No automatic emergency-service contact or injury-severity inference from camera observations.
- No autonomous public-road actuation. Physical outputs remain limited to separately authorized controlled demonstrations.
- Preserve existing privacy, security, migration, research, CI, release and acceptance gates.

## 6. Qualification requirements

Before implementation acceptance, construct deterministic unit, integration and seeded network regressions for:

- Every LC01–LC18 interaction, including simultaneous combinations rather than isolated happy paths.
- Repeated emergency requests, FIFO ties, stale/replayed/cancelled requests and ordinary-demand recovery.
- Simultaneous upstream reservations, partial consumption, reservation expiry, duplicate/reordered messages, communication partition and coordinator failure.
- Threshold boundary/noise cases and timing oscillation.
- Blocked movements, bounded debt, partial service accounting and verified departure failures.
- Incident evidence unavailable/contradictory, pre-authorized automatic recovery and cases requiring continued protection.
- Local-first arbitration against centralized gridlock recovery.
- Multiple camera/sensor failures, fixed-time fallback, persistent warnings, reconnection and staged AI restoration.
- Stale decision tokens, configuration changes and final pre-execution rejection.
- API/data compatibility, deterministic replay, failure isolation and regression of existing safety interlocks.

Record code SHA, branch, VERSION, baseline, scenario settings, seeds, sample sizes, units, provenance and uncertainty. Compare with unchanged baselines; retain negative and inconclusive results. Synthetic scenarios are not field evidence. Software CI is not Windows, hardware, controlled-junction or public-road qualification.

## 7. Repository and release control

- This file is a documentation-only consolidation. It does not amend or replace the detailed WL01–WL12 wording.
- Existing implementation sequence, UI00–UI06 authorization, OT workstream gates, research freeze, migration gates, roadmap objective counts and safety interlocks remain unchanged.
- Stable version and passed baseline remain `0_6_5`; no version increment is warranted for this documentation-only record.
- No runtime, firmware, API, schema, saved-data, UI, hardware or physical-output changes are included.
- No branch cleanup, merge, release promotion, owner PASS, CI qualification or field validation is implied by this record.

**Document control:** `WORKING_LOGIC.md` remains the authority for WL01–WL12. This audit records the ten explicit LC approvals and eight policy-derived resolutions, with the compatibility conditions necessary to preserve the approved policies. Existing source/tests and release gates remain authoritative for actual implementation status.
