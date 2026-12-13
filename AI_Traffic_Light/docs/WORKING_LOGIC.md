# M.E.S.H. — Working logic decisions

Status: owner-approved policy record, planning only. This document supplements [ROADMAP.md](ROADMAP.md) and does not replace its implementation sequence or gates. Existing source and tests define current runtime behavior. No implementation, release promotion, physical output, or public-road authority is authorized by recording decisions here.

## WL01 — Traffic priority hierarchy

**APPROVED — Option B (Balanced fairness), 13 December 2026.**

Highest to lowest, among eligible competing requests:

1. Incident protection
2. Active pedestrian clearance
3. Verified emergency priority
4. Overdue pedestrian / vehicle demand
5. Vehicle class priority
6. Network cooperation
7. Ordinary local demand
8. Normal timing

Overdue pedestrian and ordinary vehicle demands share one fairness tier, above discretionary class preference and network optimization. Tie-breaking within that tier, waiting thresholds, timing adjustments, emergency verification/duration and recovery rules remain unresolved and require separate review. Reconsider deferred demand after bounded higher-priority service; ranking alone never grants immediate green or establishes a guaranteed maximum wait.

### Mandatory constraints

- Never publish conflicting movement permissions or interrupt required pedestrian clearance to serve emergency traffic.
- Preserve protected minimum phase durations, safe transitions and applicable clearance intervals. Incident protection must itself use safe, validated handling.
- Reject stale, unsupported or unverified priority requests; unknown occupancy is not proof of clearance.
- Do not release vehicles into an unsafe or blocked receiving road.
- No autonomous public-road actuation. Physical output remains restricted to separately authorized controlled demonstrations; existing safety, privacy, security, migration, CI and acceptance gates remain active.
- Policy is a target for later simulation/virtual implementation and qualification, not a certified road-control specification.

### Implementation baseline and future verification

Reviewed feature-branch source at `0bee718d58122bacad17e50cb9007e0bcedcfb64`: [network_policy_arbiter.py](../apps/pc-studio/backend/app/services/network_policy_arbiter.py), [signal_rules.py](../apps/pc-studio/backend/app/services/signal_rules.py), [crosswalk_signal_coordinator.py](../apps/pc-studio/backend/app/services/crosswalk_signal_coordinator.py), and [crosswalk_signals.py](../apps/pc-studio/backend/app/services/crosswalk_signals.py). The existing isolated network experiment arbiter explicitly ranks pedestrian maximum waiting time, but not vehicle maximum waiting time as a separate overlay; local ranked scenarios already include vehicle waiting. Virtual crosswalk conflict arbitration is separate. Do not claim the approved order is implemented universally.

Future qualification must include competing incident/emergency, active clearance/emergency, overdue vehicle/class priority, overdue vehicle/network, overdue pedestrian/network, simultaneous overdue pedestrian/vehicle, repeated requests, stale inputs and blocked movements; preserve single-owner overlay arbitration, deterministic evidence, protected transitions and existing contracts. Reuse existing owners, not parallel controllers. Compare against the unchanged baseline under matched scenarios; report failures and limitations.

## WL02 — Adaptive signal timing

**APPROVED — Option C (Hybrid adaptive timing), 13 December 2026.**

Retain ranked rules with bounded demand-severity-based adjustments and stability checks. WL01 Balanced fairness and all mandatory safety constraints remain controlling. Determine eligible policy authority first; compute bounded timing adjustments from supported, fresh demand; validate protected phase minima, clearance, conflicts and downstream capacity before applying permitted virtual timing. Record reasons and observations. Avoid repeated additive adjustments or oscillation from transient/noisy inputs.

Numerical thresholds, adjustment formulas, update frequency and phase durations remain subject to separate validation. Illustrative preview values are not approved controller parameters. Existing controller defaults, saved configuration, interfaces, and runtime behavior remain unchanged.

Future qualification: compare fixed-step baseline and hybrid candidates under identical seeded workloads; test stable/oscillating demand, repeated observations, stale data, unavailable metrics, competing priority requests, protected phase limits, fairness, and safe transitions. No performance improvement is assumed.

## WL03 — Pedestrian protection

Pending owner review; no new policy selected and no runtime change authorized. Subsequent working-logic elements remain pending.

This approval changes documentation only; VERSION and passed_baseline remain 0_6_4 at the recorded checkpoint.
