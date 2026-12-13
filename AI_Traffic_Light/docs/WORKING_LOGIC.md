# M.E.S.H. — Working logic decisions

Status: owner-approved policy record, planning only. This document supplements [ROADMAP.md](ROADMAP.md) and [WORKING_LOGIC_IMPLEMENTATION_PLAN.md](WORKING_LOGIC_IMPLEMENTATION_PLAN.md); it does not replace existing implementation sequence or gates. Existing source and tests define current runtime behavior. No implementation, release promotion, physical output, or public-road authority is authorized by recording decisions here.

## Consolidated conflict decisions (13 December 2026)

Read [LOGIC_CONFLICT_AUDIT.md](LOGIC_CONFLICT_AUDIT.md) alongside WL01–WL12: ten explicitly owner-approved LC decisions and eight policy-derived resolutions refine their interactions. The WL register remains controlling. Earlier unresolved notes in individual WL entries describe their original approval context; consult the later LC audit before designing implementation. Numerical thresholds and safety qualification remain open; no implementation or physical authority is implied.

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

**APPROVED — Option C (Comprehensive pedestrian protection), 13 December 2026.**

Preserve WL01 Balanced fairness, WL02 Hybrid adaptive timing and all mandatory safety constraints. Combine crossing occupancy, calibrated movement (position, direction and speed), crowd demand, waiting time and explicit accessibility assistance. Use supported, fresh, appropriately calibrated observations; movement estimates are advisory and cannot substitute for independently established safe clearance. No inferred disability or medical classification.

Protect existing crossing pedestrians during required clearance. Never release a conflicting movement merely because a clearance timer expires or ordinary phase/cycle limits are reached. Unknown occupancy is not proof of clearance. Persistent occupancy or uncertainty requires retained conflicting-movement protection and a separately validated protected fault/incident and recovery policy. Do not extend entry permission merely to protect pedestrians already crossing. Crowd-responsive and accessibility service remain subject to the WL01 hierarchy and protected phase sequence.

Numerical parameters, calibration acceptance, observation reliability, assistance interface and fault recovery remain subject to separate validation. Preview values are illustrative only. No runtime changes or physical signal authority are approved.

Future qualification: exercise slow/stopped pedestrians, late entry, crowds, explicit assistance requests, occupied crossing at timing cap, missing/occluded/stale/contradictory observations, calibration invalidation, emergency conflict, overdue vehicle demand, and protected recovery. Verify no conflicting grants in all executed cases, record abstention and uncertainty, and compare service/waiting metrics on matched scenarios. No field safety or accuracy claim.

## WL04 — Emergency vehicle priority

**APPROVED — Option C (Dynamic emergency corridor), 13 December 2026.**

Preserve WL01–WL03 and all mandatory safety constraints. Use staged corridor preparation along explicitly authorized routes with independent local safety validation at each intersection. Support ambulance, fire engine and police emergency requests subject to verification. Vehicle classification alone is insufficient; emergency mission/request authenticity, authorization and freshness must be established before priority. Do not use cross-intersection object tracking or persistent cross-intersection vehicle identities; route-level requests and independently validated local observations are the proposed coordination mechanism.

Incident protection and active pedestrian clearance take precedence. Reject unsafe, stale, unsupported or unauthorized requests; check downstream capacity, movement conflicts and protected transitions locally. Preparation is advisory, not a green-light grant. Use bounded priority, confirm passage or withdraw on completion, cancellation, expiry or loss of validity, and recover deferred traffic under WL01 Balanced fairness and WL02 Hybrid adaptive timing. Unknown occupancy is not proof of clearance.

Authentication, numerical parameters (including lookahead, arrival estimates and duration), communication and failure handling, and arbitration between multiple emergency requests remain subject to separate validation. No implementation or physical signal authority is approved.

Future qualification: compare local, one-hop and staged corridor operation in matched virtual scenarios, including valid/invalid mission requests, stale/replayed/cancelled requests, route changes, blocked receiving roads, occupied or uncertain crossings, incidents, simultaneous competing emergencies, lost communications, expiry, passage completion and ordinary traffic recovery. Verify independent safety authority, no conflicting grants in executed cases, and no cross-intersection object identity association. Report emergency delay, ordinary traffic delay, fairness, uncertainty and failures; no field efficacy or certification claim.

## WL05 — Vehicle class priority

**APPROVED — Option C (Context-aware class priority), 13 December 2026.**

Preserve WL01–WL04 and all mandatory safety constraints. Use conditional public transport preference based on verified service context, demand, waiting time and downstream conditions. Distinguish physical vehicle movement requirements (dimensions, acceleration, discharge and clearance) from preferential service; neither vehicle size nor class alone establishes a preferential entitlement. Do not infer passenger occupancy from vehicle class alone.

Overdue pedestrian/vehicle demand outranks discretionary class preference under WL01. Unreliable, unsupported or stale classifications must not authorize class priority. Use class-neutral service when class preference is not justified, subject to existing observation and safety constraints. Verified emergency requests remain governed by WL04. Never bypass movement conflicts, pedestrian clearance, protected transitions or receiving-road capacity.

Numerical weights, supported classes and eligibility criteria remain subject to separate validation. Illustrative preview values are not approved operational parameters. No runtime change or physical signal authority is approved.

Future qualification: compare class-neutral, fixed-weight and context-aware policies in matched virtual scenarios; include verified/unverified public transport delays, competing overdue demand, classification errors and unknown classes, mixed vehicle dimensions, repeated priority requests, blocked downstream links, and active pedestrian/emergency protection. Measure class-specific waiting, fairness, throughput and uncertainty; report negative results and do not claim passenger occupancy or field efficacy without evidence.

## WL06 — Intersection cooperation

**APPROVED — Option C (Hybrid cooperative network), 13 December 2026.**

Preserve WL01–WL05 and all mandatory safety constraints. Use independent local controllers, direct neighbour cooperation and advisory network-level optimization. Local controllers retain independent safety validation and authority to accept, modify or reject recommendations. Share aggregate traffic state (including supported queue, occupancy/capacity, flow, arrival, phase, demand and freshness information), not cross-intersection object identities. Verified emergency route requests remain subject to WL04.

Prevent downstream spillback; reject stale, unsupported or unsafe recommendations. Do not treat predicted departures as confirmed receiving capacity. Preserve overdue-demand protection and protected transitions. Maintain independently available safe local operation when coordination is unavailable; loss of coordination does not establish clearance or receiving capacity. No recommendation can override local safety constraints or the WL01 hierarchy.

Numerical parameters, communication protocols and optimization algorithms remain subject to separate validation, including capacity estimation, reservation mechanisms, coordination intervals, expiry and fault recovery. No runtime change or physical signal authority is approved.

Future qualification: compare local-only, neighbour-only, centralized advisory and hybrid approaches under matched virtual scenarios, including competing demands, blocked/full/unknown receiving roads, simultaneous upstream releases, stale/reordered/duplicate recommendations, communication loss/recovery, conflicting schedules, pedestrian clearance, emergency priority and fairness. Verify local rejection of unsafe recommendations and no cross-intersection object identity association; report throughput, waits, spillback, uncertainty and negative results. No field efficacy or certification claim.

## WL07 — Traffic prediction

**APPROVED — Option C (Multi-horizon adaptive prediction), 13 December 2026.**

Preserve WL01–WL06 and all mandatory safety constraints. Combine real-time observations, short-term and medium-term forecasts, and learned aggregate historical traffic patterns with continuous forecast correction. Use authorized, non-identifying aggregate data; no cross-intersection object tracking. Keep predicted values, observed values, data provenance and uncertainty distinguishable. Evaluate predictive reliability, reject unreliable or stale forecasts, and preserve independently safe local fallback. Historical patterns cannot override contradictory fresh observations. Predicted departures do not establish confirmed receiving capacity. Predictions and resulting recommendations remain subordinate to WL01 priority and independent local safety validation.

Prohibit uncontrolled modification of safety rules, priority hierarchy and protected transitions. Prediction horizons, algorithms, data retention and numerical parameters remain subject to separate validation; illustrative preview values are not approved settings. Forecast correction is not authorization for uncontrolled online deployment of updated models. No runtime change or physical signal authority is approved.

Future qualification: compare reactive, short-term and multi-horizon approaches against simple forecast baselines using matched scenarios and temporally separated evaluation data; test missing/stale/contradictory observations, unusual events, distribution shifts, uncertainty, unavailable history and blocked downstream roads. Measure forecast error, uncertainty calibration, coverage/abstention, waiting times, throughput and fairness. Preserve observed-versus-predicted provenance and report negative results. Scheduled synthetic arrivals do not establish field forecasting accuracy.

## WL08 — Fairness and starvation prevention

**APPROVED — Option C (Adaptive fairness with service debt), 13 December 2026.**

Preserve WL01–WL07 and all mandatory safety constraints. Within the WL01 overdue-demand tier, combine relative waiting urgency with bounded movement-level service debt for repeated deferrals. Retain appropriate debt after partial service, reduce it according to actual service delivered, and recover deferred demand after higher-priority events. Use deterministic, non-starving tie-breaking among eligible competing movements. Preserve independent local safety authority; no fairness score can override incident protection, required pedestrian clearance, verified bounded emergency priority, protected transitions, movement conflicts or receiving-road safety. Overdue demand outranks discretionary vehicle-class priority and network optimization.

Associate service debt with local movements or demand groups, not persistent personal or cross-intersection vehicle identities. Persistent blockage or unavailable observations must not authorize unsafe release; record unresolved excessive delays and handle them under separately validated protection and recovery policies. Waiting thresholds are service targets/triggers, not unconditional guarantees.

Waiting thresholds, scoring formulas, credit limits and recovery parameters remain subject to separate validation. Preview values are illustrative only. No runtime change or physical signal authority is approved.

Future qualification: compare absolute wait, relative urgency and bounded service-debt policies in matched virtual scenarios; test equal urgency, repeated deferrals, partial service, emergency recovery, persistent blocked movements, stale/unknown demand, changing queues and competing priorities. Verify deterministic tie-breaking, bounded credit, no unsafe grants and starvation prevention under explicitly stated feasible service conditions. Report mean, percentile and maximum waits, overdue-demand rates, deferrals, movement-level fairness, throughput, uncertainty and negative results.

## WL09 — Incident response

**APPROVED — Option C (Context-aware cooperative incident response), 13 December 2026.**

Preserve WL01–WL08 and all mandatory safety constraints. Use context-aware hazard assessment, movement-specific protection, operator notification and cooperative network incident advisories. Distinguish suspected, validated and unavailable evidence in both decisions and records; absence or loss of evidence is not proof that a hazard has cleared. Local controllers retain independent safety authority. Network advisories are informational/recommendatory and cannot directly grant signal movements or override local protection.

Preserve safe signal transitions and active pedestrian clearance. Near-miss predictions are advisory evidence, not automatic incident holds. Retain applicable protection until safe recovery is independently established under a separately validated process and authorized by the appropriate operator/authority. Recover deferred demand under WL08 adaptive fairness with service debt after the hazard is resolved and safe operation is re-established. Reject stale, contradictory or unsupported incident evidence; represent uncertainty explicitly rather than silently treating it as normal operation.

Do not automatically contact emergency services or infer injury severity from camera observations. Incident classifications, severity thresholds, evidence criteria, protective actions, notification rules and recovery authorization remain subject to separate validation. No runtime change or physical signal authority is approved.

Future qualification: test suspected/validated/unavailable evidence, false positives and false negatives, stationary/fallen-person and vehicle-obstruction scenarios, near-miss-only events, stale/occluded/contradictory sensors, hazards spanning movements or neighbouring intersections, communication loss, pedestrian clearance, emergency priority, safe recovery authorization and WL08 deferred-demand recovery. Verify movement-specific protection, safe transitions, local autonomy, traceable operator notification and no automatic emergency-service contact or injury inference. Report detection limits, uncertainty, false alarms, missed events, delay and recovery behaviour; no field efficacy or certification claim.

This approval changes documentation only; VERSION and passed_baseline remain 0_6_4 at the recorded checkpoint.


## WL10 — Sensor failure and degraded operation

**APPROVED — Option C (Coverage-aware graceful degradation), 13 December 2026.**

Preserve WL01–WL09 and all mandatory safety constraints. Classify sensor and observation failures by source, scope, safety relevance, freshness and validated coverage. Isolate failed sources and invalidate stale, corrupted or unsupported observations. Continue unaffected functions only when their required evidence remains independently valid. Remaining sensors may substitute only where their coverage, synchronization, calibration and reliability have been separately established for the particular movement; camera count alone does not establish redundancy or complete coverage.

When safety-critical evidence is insufficient or unavailable, retain protection for affected movements. Unknown occupancy is not proof of clearance. Neither a timeout, return to normal timing, camera reconnection nor loss of a failure alert may establish that a crossing is clear or authorize a conflicting movement. Disable only the functions dependent on failed evidence, but never preserve availability at the expense of local safety. Fixed-time operation may continue only for movements whose safe operation is independently established under validated rules.

Maintain independent local operation when network communication is unavailable; reject network recommendations whose required evidence is stale or unavailable. If prediction is unavailable, withdraw forecasts and use fresh, valid local observations only where sufficient. A controller software failure requires a separately validated protected fault response; software-level fallback is not proof of a hardware fail-safe.

Recovery is staged: verify source health; obtain new observations (never reuse pre-failure samples); validate timestamps, calibration, synchronization, coverage and inference health; restore only dependent functions whose evidence is sufficient; retain protection while uncertainty remains. Recovery authorization and hardware fail-safe behaviour remain subject to separate validation. Numerical thresholds, redundancy requirements, health criteria, degraded timing and recovery parameters are not approved by this policy record.

Future qualification: test single and multiple camera loss, partial and overlapping coverage, stale/replayed/corrupted frames, model and inference failure, timestamp drift, synchronization failure, network partition, prediction unavailability, controller failure, reconnect with stale buffers, and staged recovery. Verify failed-source isolation, per-movement coverage assessment, safe local autonomy, no release based on unknown occupancy, and no automatic restoration before fresh evidence validation. Measure availability only alongside safety interlock outcomes; report failure detection latency, false availability, recovery time and unresolved conditions. No hardware fail-safe or field-safety claim without corresponding tests.



## WL11 — Multi-camera interpretation

**APPROVED — Option C (Coverage-aware multi-camera fusion), 13 December 2026.**

Preserve WL01–WL10 and all mandatory safety constraints. Interpret observations according to verified physical coverage, calibration, synchronization, provenance and source reliability. Preserve original per-camera observations and their timestamps, model/source identifiers, coverage and uncertainty. Fuse only evidence that is sufficiently valid and compatible for the relevant physical region and decision.

Do not treat arithmetic averaging or a "complete" configured-camera status as proof of actual physical occupancy or complete physical coverage. Explicitly distinguish configured-source availability from validated physical coverage. Detect and flag material disagreement; do not conceal disagreement through averaging. Handle overlapping camera views without double-counting the same physical observation. Any cross-view association must be short-lived, local to the same intersection/crossing, necessary for deduplication, and must not create persistent personal identities or cross-intersection object tracking. Where reliable deduplication, calibration, overlap mapping or synchronization is unavailable, preserve separate observations and abstain from unsupported fusion.

Missing or stale observations are not zero occupancy. Unknown occupancy is not proof of clearance. Reject invalid, stale or incompatible evidence; report partial coverage and uncertainty. Do not infer pedestrian direction, walking speed, waiting status or accessibility/medical classification from class counts alone. Fused output remains subordinate to WL03 comprehensive pedestrian protection and WL10 coverage-aware degradation; it cannot independently authorize a conflicting movement or remove protection.

Calibration methods, synchronization tolerances, confidence thresholds, overlap handling, local association policy, fusion algorithms and physical coverage qualification remain subject to separate validation. No runtime change or physical signal authority is approved.

Future qualification: test calibrated and uncalibrated views, overlapping and non-overlapping fields, duplicate and missed detections, contradictory class labels, occlusion, partial coverage, camera movement, timestamp skew, stale/replayed frames, model changes and source loss. Compare independent observations, simple aggregation and coverage-aware fusion against ground-truth annotations in controlled/synthetic scenarios clearly labelled by evidence type. Measure duplicate/missed counts, agreement, coverage error, uncertainty, abstention and downstream safety-interlock behaviour. Verify that disagreement is visible, missing evidence never becomes zero occupancy, and no cross-intersection identity is created. Report limitations and negative results; no field accuracy or safety claim without corresponding evidence.

## WL12 — Object tracking and movement interpretation

**APPROVED — Option C (Intersection-local intelligent tracking), 13 December 2026.**

Preserve WL01–WL11 and all mandatory safety and privacy constraints. Implement independent camera-local tracking first, followed by validated, short-lived same-intersection association for deduplication and movement interpretation. Preserve source-qualified observation lifetimes and independent camera tracking; cross-view association must remain bounded by validated physical coverage, calibration, synchronization and reliable matching under WL11. Retire invalid or expired tracks; abstain from unsupported association and retain separate camera observations when necessary.

Distinguish observed and predicted movement. Calibrated speed, direction, dwell and trajectory estimates require separately established measurement validity; image-coordinate movement is not a calibrated physical trajectory. Tracking failure, occlusion, timeout or disappearance of a detection must not establish clearance. No persistent personal identities, facial recognition, cross-intersection tracking or identity-based priority decisions. Keep temporary local tracking separate from retained aggregate analytics, subject to the subsequent privacy and retention review. Preserve WL03 and WL10 protections and independent local safety authority.

Numerical parameters, tracking and association algorithms, confidence requirements, calibration and retention periods remain subject to separate validation. Follow the existing OT roadmap and gates; this decision records policy only and does not authorize runtime changes, physical outputs, migration or promotion.

Future qualification: compare camera-local tracking with bounded same-intersection association against annotated controlled or explicitly synthetic scenarios. Test occlusion, missed detections, false matches, identity switches, duplicate/replayed frames, source retirement, reconnect, calibration invalidation, contradictory views and cross-intersection boundary isolation. Measure detection and association errors, track continuity, deduplicated counts, calibrated movement error, latency, uncertainty and abstention. Verify that predicted movement cannot establish clearance or bypass safety interlocks, and no persistent or cross-intersection identity is created. Report negative results and limitations; no field accuracy or safety claim without corresponding evidence.

## WL13 — Roadside assistance (lighting and audio guidance)

Pending owner review; no new policy selected and no runtime change authorized. Subsequent working-logic elements remain pending.
