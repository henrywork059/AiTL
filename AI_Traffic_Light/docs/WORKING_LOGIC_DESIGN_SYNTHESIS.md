# M.E.S.H. — Integrated Working-Logic Design Synthesis (WL01–WL12)

**Review date:** 13 December 2026  
**Design baseline reviewed:** feature branch HEAD before this documentation update: 9833425ad3e5abe910fb7eb07df6711d43162763  
**Policy authority:** [WORKING_LOGIC.md](WORKING_LOGIC.md)  
**Academic evidence:** [WORKING_LOGIC_LITERATURE_REVIEW.md](WORKING_LOGIC_LITERATURE_REVIEW.md)  
**Implementation planning:** [WORKING_LOGIC_IMPLEMENTATION_PLAN.md](WORKING_LOGIC_IMPLEMENTATION_PLAN.md)  
**Scope:** Owner-approved WL01–WL12 only. WL13–WL15 remain deferred.  
**Status:** Integrated concept, architecture and candidate mathematical design. Planning/research only. It does not authorize runtime, firmware, API, data-schema, hardware, physical-output, migration or release changes.

---

## Subsequent conflict-resolution supplement

The [consolidated LC01–LC18 audit](LOGIC_CONFLICT_AUDIT.md) supplements this dated synthesis. The original reviewed HEAD and candidate equations remain historical design context. Use the later ten owner-approved and eight policy-derived resolutions when refining the candidate equations, arbitration and fallback. WL01–WL12 remain controlling; no parameter selection, runtime implementation, safety qualification or physical authorization follows from the audit.

## 1. Executive design statement

M.E.S.H. should be designed as a **modular, evidence-aware, locally safe traffic-management system with advisory multi-intersection cooperation**.

It is not one central AI model that directly decides every signal. It is a layered system in which:

1. independent camera and device adapters acquire observations;
2. perception services produce source-qualified detections and temporary camera-local tracks;
3. calibration and coverage services estimate what physical areas are actually observable;
4. a local state estimator constructs movement-level demand, queue, pedestrian, downstream and incident evidence;
5. a local safety supervisor determines which signal actions are admissible;
6. the approved WL01 hierarchy selects among admissible service requests;
7. bounded timing optimisation adjusts only the permitted timing variables;
8. neighbour and network services provide advisory information, never local safety authority;
9. the controller records the evidence, constraints and reasons behind each decision.

The main architectural distinction is:

> **Evidence estimates what is happening. Policy determines what should be served. The safety supervisor determines what must not happen.**

The FHWA's 2023 Traffic Signal Program Handbook reinforces a systems-engineering approach: define operational objectives, detection and communications needs, control functions, performance monitoring and operating fallbacks as one managed system [3]. Its US context is supplementary; Hong Kong TPDM and local authority govern any Hong Kong installation.

The approved working logic supplies the policy direction. Hong Kong Transport Department guidance supplies the local engineering reference. Peer-reviewed literature supplies candidate control and estimation methods. Site measurements, controlled experiments and separate engineering review are still required before selecting numerical parameters or claiming operational effectiveness.

## 2. Consolidated design principles

The twelve approved decisions are coherent when organised around six principles.

### 2.1 Safety is a constraint, not an optimisation reward

No weighted score, forecast, service debt, emergency request, network recommendation or incident classifier may compensate for a prohibited movement, incomplete required clearance, invalid safety evidence or unsafe receiving link.

The safety supervisor must be able to reject every proposed action.

### 2.2 Local control remains authoritative

Each intersection owns its phase state, conflict checks, evidence sufficiency and final action validation. Network services exchange aggregate state and recommendations. They do not command a local green or transfer object identities between intersections.

This is consistent with decentralised maximum-pressure research, while the finite-storage literature explains why downstream capacity must be included [4, 7, 18].

### 2.3 Observation, inference and prediction are different data types

A detected object is not automatically a queue member. A predicted position is not an observed position. A configured camera is not proof of physical coverage. An absent detection is not necessarily an empty crossing.

All decision inputs must preserve source, timestamp, model/configuration, calibration, uncertainty and validity.

### 2.4 Efficiency and fairness are jointly evaluated

Mean delay and throughput are insufficient. The system must also report tail waiting time, movement-level service, pedestrian waiting, spillback and deferred-demand recovery. Queue-based maximum-pressure methods have important throughput properties, but delay-based research identifies excessive waiting for low-volume movements as a fairness problem [4, 5].

### 2.5 Cooperation and prediction are advisory

Neighbour information, learned historical patterns and multi-horizon forecasts may improve local decisions only when fresh, sufficiently reliable and compatible with local evidence. They cannot change the WL01 order or safety rules.

### 2.6 Privacy and explainability are architectural requirements

Temporary local tracks, source-level observations and aggregate outputs must have purpose limitation, access control, retention rules and auditable provenance. Hong Kong PCPD guidance requires necessity/proportionality assessment and a privacy impact assessment where CCTV processes personal data; individual tracking functions need strong justification [16].

---

## 3. Integrated system architecture

### 3.1 Logical pipeline

The recommended logical flow is:

1. **Device and transport layer** — ESP32-CAM/OV2640, supported IP cameras and simulation sources. Each source has an independent connection/session lifecycle.
2. **Observation registry** — source identity, generation, frame sequence, capture/receive timestamps, health, provenance and retirement state.
3. **Perception layer** — detector outputs with class, confidence, geometry and model identity.
4. **Camera-local tracking** — independent short-lived tracks for each camera. A track is never assumed to be a persistent person or vehicle identity.
5. **Calibration and coverage layer** — image-to-road mapping, visible regions, overlap, synchronization and uncertainty.
6. **Movement-state estimation** — vehicle/pedestrian demand, queue candidates, waiting, occupancy, downstream storage and movement estimates.
7. **Local safety supervisor** — conflict graph, phase-transition constraints, pedestrian protection, evidence sufficiency, emergency validation and receiving-road checks.
8. **Local policy arbiter** — WL01 priority, WL05 class eligibility and WL08 fairness within the approved priority tier.
9. **Timing optimiser** — WL02 bounded adjustment inside the locally approved feasible timing set.
10. **Cooperation and advisory services** — WL04 route requests, WL06 neighbour/network advice, WL07 forecasts and WL09 incident advisories.
11. **Decision/evidence recorder and operator interface** — observed context, inferred state, uncertainty, selected tier, rejected alternatives, reason codes and fault state.
12. **Output boundary** — existing virtual/simulation output only unless a separate, explicit controlled-demonstration authorization and independent hardware safety design exist.

### 3.2 Separation of authority

| Component | May do | Must not do |
|---|---|---|
| Camera adapter | Acquire frames and report transport health | Infer clearance from connection status |
| Detector/tracker | Estimate objects and short-lived movement | Authorize signal release |
| Coverage/fusion | Estimate supported physical observations | Turn missing evidence into zero occupancy |
| Forecast service | Predict future aggregate demand with uncertainty | Override current safety evidence |
| Network coordinator | Recommend coordination using aggregate state | Command local green or share object identity |
| Emergency service | Submit verified route-level request | Obtain priority from vehicle appearance alone |
| Incident service | Classify evidence and advise protection | Infer injury severity or contact emergency services automatically |
| Local safety supervisor | Reject unsafe movements and transitions | Be bypassed by an optimiser |
| Policy arbiter | Select among eligible requests by WL01 | Reorder the approved hierarchy |
| Timing optimiser | Adjust permitted timing variables | Shorten mandatory clearance or alter safety rules |
| Output adapter | Publish explicitly permitted virtual/demo state | Actuate public-road signals |

This separation also supports future hardware-independent interfaces: the same policy can be evaluated against simulation observations and controlled device observations without conflating their provenance.

---

## 4. Formal safety and priority model

This is the most important integration decision.

### 4.1 Conflict graph

Represent each physical vehicle or pedestrian movement as a node in a conflict graph:

\[
G_c=(M,E_c)
\]

where \(M\) is the set of movements and \((m_i,m_j)\in E_c\) means that the two movements cannot receive simultaneous right-of-way under the verified junction geometry.

A candidate stage \(S\subseteq M\) must be a conflict-free set:

\[
\forall m_i,m_j\in S,\quad (m_i,m_j)\notin E_c.
\]

The graph must come from verified geometry and signal engineering, not merely from visual proximity or automatically generated network links.

### 4.2 Safety-admissible action set

Let \(x_t\) represent the current local state and \(a\) a proposed phase/stage action. Define:

\[
\mathcal A_{\mathrm{safe}}(x_t)=
\{a\in\mathcal A:
C_{\mathrm{conflict}}\land
C_{\mathrm{transition}}\land
C_{\mathrm{pedestrian}}\land
C_{\mathrm{evidence}}\land
C_{\mathrm{receiving}}\}.
\tag{1}
\]

The five conditions mean:

- no conflicting movement permission;
- required minimum green, amber, intergreen and transition sequence preserved;
- active pedestrian clearance and required crossing protection preserved;
- safety-critical observations are sufficiently valid for the proposed action;
- downstream receiving conditions do not make the release unsafe.

If safety-critical evidence is unavailable, the relevant action is excluded or the controller retains the separately validated protective state. A timeout does not make the action admissible.

### 4.3 Reconcile WL01's hierarchy with mandatory safety

WL01's approved ranking remains exactly:

1. Incident protection
2. Active pedestrian clearance
3. Verified emergency priority
4. Overdue pedestrian / vehicle demand
5. Vehicle class priority
6. Network cooperation
7. Ordinary local demand
8. Normal timing

There is an important semantic distinction required to preserve the already-approved mandatory constraints:

- **Incident protection is a movement-specific protective overlay.** It can prohibit or hold unsafe movements and can require operator notification.
- **Active pedestrian clearance is a non-interruptible protected state.** The controller must allow the required safe clearance to complete.
- **The ranking is applied only after the safety supervisor has excluded inadmissible actions.**

Therefore, the fact that incident protection is ranked first must never be interpreted as permission to interrupt active pedestrian clearance. The hierarchy orders competing eligible service requests; it does not override the safety envelope.

Among admissible alternatives, select lexicographically:

\[
a_t^*=
\operatorname{lexargmax}_{a\in\mathcal A_{\mathrm{safe}}(x_t)}
(r_1(a),r_2(a),\ldots,r_8(a)).
\tag{2}
\]

This is preferable to one unrestricted weighted sum: no arbitrarily large low-priority score can buy precedence over a higher-ranked eligible request.

### 4.4 Decision record

Every decision should record:

- local intersection and movement;
- current phase and permitted transition;
- source observations and their freshness;
- evidence state and uncertainty;
- active protective constraints;
- eligible priority requests and their WL01 tier;
- selected request and reason;
- rejected requests and rejection reason;
- timing adjustment, if any;
- network/prediction advice accepted or rejected;
- resulting virtual output and state-transition identifier.

This makes decisions reproducible and supports later safety review.

---

## 5. Common evidence and state model

### 5.1 Source-qualified observation

A camera observation should be represented conceptually as:

\[
z_c=
(source,\ generation,\ sequence,\ t_{capture},\ t_{receive},
model,\ calibration,\ measurement,\ uncertainty,\ provenance).
\tag{3}
\]

The source generation prevents late frames from a retired or replaced camera session being treated as current. Capture time, not only receive time, is required to estimate observation age.

A candidate validity predicate is:

\[
V_c(t)=
I(age_c\leq\tau_c)
I(generation_c=current)
I(health_c=valid)
I(calibration_c=valid)
I(sync_c=valid)
I(model_c=qualified).
\tag{4}
\]

All thresholds and qualification criteria remain unresolved. This is a contract structure, not a selected set of values.

### 5.2 Evidence state is not a confidence score alone

For each movement, retain categorical evidence states:

- **Sufficient:** required source, coverage, freshness and calibration conditions are satisfied.
- **Partial:** some relevant evidence exists, but not enough for all intended functions.
- **Unavailable:** evidence is absent, stale, retired or invalid.
- **Contradictory:** valid sources disagree beyond the validated compatibility limits.

For pedestrian crossing occupancy, use:

\[
O_p\in\{\mathrm{occupied},\mathrm{verified\_clear},\mathrm{unknown}\}.
\tag{5}
\]

The state verified_clear requires a separately validated evidence procedure for that physical crossing. It must not be produced solely because a detector currently returns no bounding box. If coverage, freshness, calibration or detector reliability is insufficient, the state remains unknown.

### 5.3 Per-movement coverage

A configured-camera count is not a coverage measure. Define a physical coverage relation \(C_{cm}\) only after calibration and site review establish that camera \(c\) can observe the relevant region of movement \(m\).

The movement's evidence state is derived from the set of valid, compatible sources:

\[
\mathcal E_m(t)=
\{z_c:C_{cm}=1\land V_c(t)=1\}.
\tag{6}
\]

A source loss can reduce \(\mathcal E_m\) without affecting unrelated movements. This is the basis of WL10's coverage-aware degradation.

---

## 6. Unified traffic and pedestrian estimation

### 6.1 Vehicle queue conservation

For movement \(m\), define:

- \(Q_m(k)\): queue at the beginning of interval \(k\), vehicles or PCU (choose one unit consistently);
- \(A_m(k)\): arrivals during the interval;
- \(D_m(k)\): departures during the interval;
- \(S_m\): saturation flow in the same traffic unit per hour;
- \(g_m(k)\): effective green in seconds.

The basic queue equation is:

\[
Q_m(k+1)=\max(0,Q_m(k)+A_m(k)-D_m(k)).
\tag{7}
\]

The discharge constraint is:

\[
D_m(k)\leq \frac{S_m g_m(k)}{3600}.
\tag{8}
\]

This is a store-and-forward approximation. It is not a substitute for microscopic vehicle interactions, lane-changing, pedestrian yielding or measured queue geometry.

**Important distinction:** observed departures are not necessarily demand. If a downstream queue blocks a movement, stop-line discharge may fall even while upstream demand remains high. Demand estimation must not treat blocked discharge as low demand.

### 6.2 Finite downstream storage

Let \(K_j\) be the physical storage capacity of downstream link \(j\), and \(Q_j(k)\) its occupancy. The free storage is:

\[
R_j(k)=\max(0,K_j-Q_j(k)).
\tag{9}
\]

Over an interval, total incoming flow must satisfy the available storage after accounting for verified downstream departures:

\[
\sum_i F_{ij}(k)
\leq K_j-Q_j(k)+D_j^{out}(k).
\tag{10}
\]

This is a simplified receiving-capacity constraint. Actual lane storage, turning movements, shared lanes and blocking must be represented in the site/simulation model.

A network recommendation cannot treat predicted downstream departures as confirmed free space. WL06 must use fresh local receiving evidence or abstain.

### 6.3 Capacity-aware network pressure

A candidate pressure template inspired by capacity-aware backpressure is:

\[
P_{ij}=
S_{ij}
\left[
\phi\left(\frac{Q_i}{K_i}\right)
-r_{ij}\phi\left(\frac{Q_j}{K_j}\right)
\right],
\tag{11}
\]

where \(r_{ij}\) is a turning proportion and \(\phi\) is a monotonic congestion transform. This is a M.E.S.H. candidate formulation, not a verbatim reproduction of one published controller. The exact model must be selected and tested against finite link storage and the actual network topology [7]. A 2026 study on enhanced queue-based maximum-pressure control specifically examines turning-ratio estimation, movement saturation flow and shared-lane movements; these are important modelling issues for M.E.S.H., but its reported simulation results do not establish performance for this project [18].

---

## 7. Signal timing and adaptive control

### 7.1 Hong Kong timing baseline

The latest official TPDM page identifies the **August 2026 edition** of Volume 4 as current at this review date [1]. It should replace the March 2026 edition cited in the earlier draft.

For an isolated signal installation with approximately constant mean traffic and random arrivals, TPDM §2.4.6 gives:

\[
C_0=\frac{1.5L+5}{1-Y},
\qquad
Y=\sum_p y_p,
\qquad
y_p=\frac{q_p}{S_p}.
\tag{12}
\]

A practical cycle estimate is:

\[
C_p=\frac{0.9L}{0.9-Y}.
\tag{13}
\]

The effective green split is:

\[
g_p=\frac{y_p}{Y}(C-L).
\tag{14}
\]

Here \(L\) is total lost time per cycle, \(q_p\) the critical design flow and \(S_p\) saturation flow. Units must be consistent. The equations are baseline design calculations under their stated assumptions, not an adaptive control algorithm.

The August 2026 TPDM says that new junction designs should limit maximum operating cycle time to 90 seconds; it also cautions that pedestrian minimums can dictate green times and distort ordinary split calculations. A full pedestrian stage adds lost time in signal calculations [1]. The TPDM also states that signal calculation is a starting point and that on-site observation may justify incremental adjustments.

### 7.2 Bounded adaptive timing

Separate the discrete stage-selection problem from continuous green-time adjustment. First choose a permissible next stage through the safety and priority layers. Then adjust only the timing variables allowed for that stage.

A candidate bounded objective is:

\[
\mathbf g_{k+1}=
\arg\max_{\mathbf g\in\mathcal G_{\mathrm{safe}}}
\left[
\sum_p P_p g_p
-\lambda_g\|\mathbf g-\mathbf g_k\|_2^2
-\lambda_s N_{\mathrm{switch}}
\right].
\tag{15}
\]

Subject to:

\[
g_{p,\min}\leq g_p\leq g_{p,\max},
\quad
\sum_p g_p=C-L,
\quad
|g_p-g_{p,k}|\leq\Delta_g.
\tag{16}
\]

The penalty terms discourage abrupt timing changes and unnecessary switching. All limits, coefficients and update frequency remain unapproved. Mandatory phase, pedestrian and intergreen constraints are hard constraints, not penalty terms.

### 7.3 Vehicle-class capacity is not preferential priority

The August 2026 TPDM gives passenger-car-unit factors for signal calculations, including 2.0 PCU for a through bus/coach and 1.5 PCU for a public light bus [1]. These approximate traffic-flow effects; they are not passenger occupancy estimates or a reason to prioritise a vehicle.

WL05 must keep two separate quantities:

- physical discharge/capacity effect, such as PCU and vehicle dimensions;
- discretionary priority eligibility, such as verified public-transport service lateness/headway and downstream conditions.

Conditional transit-priority research supports this distinction: priority requests based on service reliability can improve bus reliability while generating fewer requests than unconditional priority [8].

---

## 8. Pedestrian service and accessibility

WL03 must be built from geometry and signal engineering first, with sensing as additional evidence.

### 8.1 Crossing time

The August 2026 TPDM §3.2.5 generally allows a design walking speed of 1.2 m/s and says a longer flashing-green period using 0.9 m/s may be considered for elderly people, people with disabilities or exceptionally heavy pedestrian flow [1].

A basic geometric estimate is:

\[
T_{\mathrm{walk}}=\frac{D_{\mathrm{design}}}{v_{\mathrm{design}}}.
\tag{17}
\]

The design distance must follow the TPDM's kerb-to-kerb and refuge rules. Full green and flashing green have different purposes: the manual requires sufficient total pedestrian time, and the flashing-green interval must allow a pedestrian who entered at the last second of full green to reach a safe refuge. Where a central refuge divides the crossing, the carriageways are treated separately under the relevant rules [1].

The manual's pedestrian capacity check is:

\[
PC=K\cdot GTP\cdot W,
\qquad
GTP=\frac{G_{ped}+F_{ped}}{C},
\qquad
K=1900\;\mathrm{ped/(m\cdot h)}.
\tag{18}
\]

This is a capacity check, not an occupancy detector or clearance guarantee. TPDM §3.2.6 also recommends, wherever possible, average pedestrian reservoir space of 0.2 m²/person [1].

### 8.2 Accessibility is not inferred from appearance

The TPDM describes pedestrian push buttons, electronic audible traffic signals and tactile units. M.E.S.H. should complement, not silently replace, the established accessible crossing facilities. An explicit assistance request can be supported; disability or medical status must not be inferred from a camera.

### 8.3 Occupancy and release

The controller must distinguish waiting demand from people already crossing. Crowd demand may influence service selection, but must not cause the controller to extend entry permission in a way that conflicts with the approved phase sequence. If a crossing remains occupied or occupancy is unknown, do not release a conflicting movement merely because the clearance timer expired.

The vision system is not the sole authority for proving the crossing clear. A separately validated protected fault/recovery procedure is required.

---

## 9. Priority, emergency and incident services

### 9.1 WL04 — Emergency corridor

An emergency corridor is a sequence of **route-scoped requests**, not cross-intersection object tracking.

A candidate ETA at intersection \(i\) is:

\[
\widehat T_i^{arr}
=t_0+\sum_{\ell\leq i}\frac{d_\ell}{\widehat v_\ell}
+\sum_{j<i}\widehat T_j^{delay}.
\tag{19}
\]

The ETA must carry uncertainty, freshness and route provenance. Every receiving intersection independently checks the request, authorization, route, local conflicts, pedestrian protection, incident holds and downstream capacity. Corridor preparation is advisory; it is not a green grant.

Research on emergency pre-emption identifies queue spillback and the extra delay imposed on non-priority traffic as important design concerns. A 2024 study evaluated route queue management and post-passage recovery on a real road network in Hsinchu, Taiwan [9]. The Hong Kong TPDM also describes route-based green-wave arrangements for fire appliances through the area's traffic-control system [1].

The owner-approved M.E.S.H. policy remains stricter than any generic foreign example: do not interrupt active pedestrian clearance. US FHWA pre-emption guidance is background engineering literature, not Hong Kong legal authority and not permission to weaken M.E.S.H.'s approved constraints [2].

### 9.2 WL05 — Conditional class preference

For a verified scheduled service, a candidate lateness estimate is:

\[
L_b=\max(0,t_b^{pred}-t_b^{sched}).
\tag{20}
\]

For headway-based service:

\[
E_b=\max(0,h_b^{actual}-h_b^{target}).
\tag{21}
\]

These variables can support eligibility only when service identity/context is reliable. A class label alone does not prove route, mission, occupancy or entitlement. Overdue demand remains above class preference.

### 9.3 WL09 — Incident response

Use evidence states such as suspected, validated and unavailable. Surrogate conflict measures may help screen events:

\[
TTC=\min\{\tau>0:\mathcal O_1(t+\tau)\cap\mathcal O_2(t+\tau)\neq\varnothing\},
\tag{22}
\]

where the occupied regions are predicted from estimated trajectories, and:

\[
PET=t_{2,\mathrm{enter}}-t_{1,\mathrm{exit}}.
\tag{23}
\]

FHWA's SSAM defines TTC and PET as surrogate measures calculated from trajectories [14]. They are not proof of injury, collision severity or a validated incident classification. Near-miss predictions remain advisory. An incident response must identify the affected movements, notify the operator, preserve safe transitions and retain protection until recovery is independently established and authorized.

---

## 10. Prediction, fusion and tracking

### 10.1 WL07 — Multi-horizon prediction

Use current observations as measurements and forecasts as uncertain estimates. A generic state-space representation is:

\[
x_{t+1}=F x_t+B u_t+w_t,
\qquad
y_t=H x_t+v_t.
\tag{24}
\]

The predicted state and covariance are:

\[
\widehat x_{t+1|t}=F\widehat x_{t|t}+Bu_t,
\qquad
P_{t+1|t}=FP_{t|t}F^T+Q.
\tag{25}
\]

A forecast must publish its horizon, source window, model identity and uncertainty. Evaluate it against persistence and historical-average baselines using time-separated validation. A predicted departure is not confirmed receiving capacity, and a forecast cannot override contradictory fresh observations.

The 2025 systematic survey of nearly 350 traffic-prediction studies identifies data quality, methods and transferability as major issues [10]. This supports explicit uncertainty and abstention rather than unconditional reliance on a learned forecast.

### 10.2 WL11 — Multi-camera interpretation

Preserve each camera's raw observation separately. For a calibrated planar road region, a homography maps image point \(p_c\) to a common ground plane:

\[
\widetilde X_c=H_c p_c,
\qquad
X_c=\left(\frac{\widetilde X_1}{\widetilde X_3},
\frac{\widetilde X_2}{\widetilde X_3}\right).
\tag{26}
\]

This assumes a suitable planar surface and valid camera calibration. Ramps, kerbs, elevation and camera movement require additional treatment.

If covariance estimates are available, a candidate association gate is:

\[
d^2=(X_a-X_b)^T(\Sigma_a+\Sigma_b)^{-1}(X_a-X_b).
\tag{27}
\]

This is a statistical compatibility measure, not an identity proof. If calibration, synchronization, coverage or association confidence is insufficient, abstain from fusion and retain separate observations. Do not average per-camera counts to manufacture a unique physical count.

### 10.3 WL12 — Camera-local tracking before local association

A camera-local constant-velocity state may be represented as:

\[
x_t=[X_t,Y_t,V_{X,t},V_{Y,t}]^T,
\]

\[
x_{t|t-1}=F(\Delta t)x_{t-1|t-1},
\quad
F(\Delta t)=
\begin{bmatrix}
1&0&\Delta t&0\\
0&1&0&\Delta t\\
0&0&1&0\\
0&0&0&1
\end{bmatrix}.
\tag{28}
\]

A metric speed estimate is:

\[
\widehat v_t=
\frac{\|X_t-X_{t-\Delta t}\|}{\Delta t}.
\tag{29}
\]

It is valid only with calibrated metric coordinates, trustworthy timestamps and correct association. Pixel displacement alone is not speed in metres per second.

The implementation order is:

1. independent camera-local tracking;
2. source-generation, timestamp and expiry correctness;
3. calibration, synchronization and physical coverage qualification;
4. short-lived same-intersection association only where needed and validated;
5. separate observed, predicted, stale and unavailable movement states.

ByteTrack is a relevant tracking-by-detection reference, particularly for low-confidence detections during occlusion [13]. It is a candidate algorithm, not a mandatory adoption decision or a guarantee of performance on M.E.S.H.'s camera views.

Track disappearance, timeout, occlusion or failed association must never establish crossing clearance. No persistent personal identities, facial recognition or cross-intersection object tracking.

### 10.4 Privacy boundary

The absence of facial recognition does not automatically make temporary tracking anonymous. If footage or derived data can identify an individual, the Hong Kong PDPO and PCPD guidance may apply. Complete a privacy impact assessment, purpose/necessity review, access controls, retention policy, transparency/notice review and security assessment before real deployment [16].

---

## 11. WL01–WL12 consolidated traceability

| Decision | Integrated subsystem | Academic/engineering basis | Required output/evidence |
|---|---|---|---|
| WL01 Balanced fairness | Local policy arbiter | Delay fairness and constrained scheduling [4–6] | Lexicographic decision trace; no lower-tier override |
| WL02 Hybrid adaptive timing | Timing optimiser | TPDM cycle/split design; responsive control [1–3] | Bounded timing changes; stability and phase-switch tests |
| WL03 Comprehensive pedestrian protection | Pedestrian state + safety supervisor | TPDM crossing timing/capacity; pedestrian queue control [1, 6] | Geometry, clearance, occupancy state, false-clear tests |
| WL04 Dynamic emergency corridor | Verified route-request service | TPDM green-wave; route pre-emption and recovery [1, 2, 9] | Authorized route, ETA uncertainty, local validation and recovery |
| WL05 Context-aware class priority | Class eligibility estimator | Conditional transit priority [8] | Verified service context, lateness/headway, downstream state |
| WL06 Hybrid cooperative network | Neighbour advisory coordinator | Distributed maximum pressure and finite-storage backpressure [4, 7] | Aggregate state, freshness, capacity and local accept/reject |
| WL07 Multi-horizon prediction | Forecast service | Traffic forecasting reviews [10, 11] | Horizon-specific forecast, uncertainty, baseline comparison |
| WL08 Adaptive fairness with service debt | Movement-level fairness ledger | Delay fairness and proportional service [5, 6] | Deferral/service history, bounded debt, tail-wait evaluation |
| WL09 Cooperative incident response | Incident evidence service | Incident research and SSAM surrogate conflicts [14] | Suspected/validated/unavailable, movement protection, operator record |
| WL10 Coverage-aware degradation | Source health and evidence supervisor | Detector fault monitoring [1, 3, 15] | Per-source/per-movement health, isolation and staged recovery |
| WL11 Coverage-aware fusion | Calibration and fusion service | Multi-camera tracking/fusion review [12] | Calibration, sync, overlap, provenance, disagreement/abstention |
| WL12 Intersection-local tracking | Camera-local tracker and temporary local association | ByteTrack and multi-camera tracking literature [12, 13] | Track lifecycle, association error, observed/predicted separation |

The table maps owner decisions to supporting research. It does not claim that the research proves the exact owner-selected ranking, formulas or parameter values.

---

## 12. Parameter identification and qualification

No numerical values should be silently copied from a paper or preview. Each parameter requires an evidence record.

| Parameter group | Data needed | Estimation/validation method |
|---|---|---|
| Junction geometry/conflicts | Surveyed lanes, paths, stop lines, refuges, conflict points | Engineering drawing and independent conflict review |
| Saturation flow | Discharge observations, lane width, gradient, turning mix, bus stops | TPDM baseline plus repeated site measurements |
| Queue and arrival rates | Annotated counts, upstream demand, departures, blocked-flow evidence | Compare detector estimates with manual counts/simulator truth |
| Pedestrian timing | Kerb/refuge geometry, walking path and applicable signal sequence | TPDM calculation and on-site review |
| Pedestrian occupancy | Full crossing coverage, visibility, annotation, missed detections | False-clear testing across occlusion, crowd and lighting |
| Camera calibration | Intrinsics/extrinsics, road plane, control points | Reprojection residuals and independent surveyed points |
| Synchronization | Capture timestamps, clock offsets, frame age | Timestamp-offset measurement and skew fault injection |
| Tracking | Annotated sequences, detection errors, occlusion, camera movement | HOTA/IDF1/MOTA plus task-specific continuity and association errors |
| Forecasting | Time-stamped movement-level series and external covariates | Temporal holdout, baseline comparison, interval calibration |
| Fairness debt | Eligibility, deferral, partial service and recovery logs | Matched scenarios, sensitivity analysis and conditional proof |
| Emergency corridor | Authorized route, distance, travel-time distribution, queues | ETA interval calibration and invalid-request tests |
| Network capacity | Link geometry, storage, turning proportions, downstream occupancy | Capacity-aware simulation and blocked-link fault tests |
| Incident advisory | Reviewed trajectory/conflict annotations | TTC/PET distribution, precision/recall, false alarms/hour |
| Source degradation | Disconnect, stale/replay, corrupt frame, model fault | Fault injection and independent safety-state verification |

Every parameter proposal must include units, provenance, sample size, uncertainty, assumptions, test coverage, fallback behaviour and owner approval where it changes the previously unresolved policy.

---

## 13. Experimental design

### 13.1 Controller baselines

Use matched scenarios to compare:

- **B0 — Fixed-time:** documented reproducible baseline.
- **B1 — Local adaptive:** local evidence and adaptive timing, no neighbour advice.
- **B2 — Cooperative advisory:** local adaptive plus validated aggregate neighbour information.
- **B3 — Integrated candidate:** only after all relevant WL dependencies are individually qualified.

The same geometry, demand, initial queues, pedestrian arrivals, emergency requests and random seeds must be used across the compared controllers.

### 13.2 Measures

Report at least:

- mean, median, 95th-percentile and maximum vehicle waiting/delay;
- pedestrian waiting and clearance outcomes;
- movement-level queue length and queue integral;
- throughput by road-user class with units;
- movement service ratios and Jain's fairness index;
- downstream blocked time and spillback events;
- emergency route travel time and ordinary-traffic recovery;
- forecast MAE/RMSE and prediction-interval coverage;
- tracking continuity, false matches, missed detections and latency;
- incident-advisory precision, recall and false alarms/hour;
- source-failure detection and staged recovery time;
- safety-interlock violations and false-clear events.

A candidate fairness index is:

\[
J_f=\frac{(\sum_{m=1}^{M}u_m)^2}
{M\sum_{m=1}^{M}u_m^2},
\tag{30}
\]

where \(u_m\) is a consistently defined movement-level service ratio. Do not combine vehicle and pedestrian counts into one unnormalised ratio.

### 13.3 Statistical discipline

For each experiment, record commit SHA, configuration, simulator/version, seed, replication count, scenario demand, units, methods and data provenance. Use multiple independent seeds, paired comparisons and confidence intervals. Report null, negative and inconclusive results. FHWA's adaptive-signal validation guidance similarly recommends selecting measures of effectiveness that map directly to the stated operational objectives, including throughput, queues, access equity and route performance [28].

Safety outcomes must be reported separately. A single conflicting permission, false clearance or stale emergency request acceptance cannot be averaged away by a lower mean delay.

Synthetic traffic and generated video are not field observations. Simulator performance is not hardware performance. CI is not field or safety qualification.

---

## 14. Implementation dependency and work sequence

The existing implementation plan remains the controlling work sequence. The integrated design clarifies the intended order within it:

1. **WP00 — Current-state and contract audit.** Map each WL requirement to the existing source owner, tests, data contracts and current evidence status. Reconcile the existing OT workstream; do not create a parallel tracker or controller.
2. **WP01 — Local safety and priority foundation.** Establish the conflict model, protected transition contract, safety-admissible action set and WL01 arbitration semantics. Unit tests can use injected evidence; this does not imply physical actuation.
3. **WP02 — Sensor health and degraded operation.** Establish freshness, source generation, calibration, synchronization, per-movement coverage and staged recovery. This is a prerequisite for relying on camera evidence.
4. **WP03 — Local demand, timing and fairness.** Implement only after the relevant demand evidence is supported. Integrate WL02, WL05 and WL08 without allowing them to bypass WP01.
5. **WP04 — Multi-camera interpretation and tracking.** Camera-local tracking first; then calibrated coverage-aware fusion; then short-lived same-intersection association. Preserve the OT dependency gates.
6. **WP05 — Cooperative network foundation.** Exchange aggregate state and advisory recommendations with freshness, finite-storage checks and independent local rejection.
7. **WP06 — Emergency, prediction and incident services.** Add route-scoped verified emergency requests, uncertainty-aware forecasts and operator-centred incident response with controlled recovery.

This sequence does not replace the existing roadmap's 39 objectives, UI00–UI06 sequence, functional-first priority, OT gates, migration gates or CI rules. Any implementation package still requires a fresh current-HEAD audit and separate authorization under the repository's development rules.

---

## 15. Important unresolved design questions

The literature supports the overall architecture but does not settle the following:

1. What exact local movement/conflict geometry and receiving-storage map will be used for each test junction?
2. Which existing service is the authoritative owner of phase state, conflict arbitration and final virtual output?
3. What observation-quality evidence is sufficient to mark a crossing verified_clear, rather than unknown?
4. What calibrated movement estimates are sufficiently accurate for queue, speed and arrival-rate estimation?
5. Which traffic-demand and fairness parameters are robust across low, high and oversaturated conditions?
6. What service-debt update and tie-breaking rules can be justified under repeated higher-priority interruption?
7. What is the authorized source and protocol for emergency route requests?
8. Which network message schema and freshness/expiry policy are appropriate?
9. Which forecast horizons and uncertainty criteria outperform simple baselines on held-out data?
10. What incident evidence supports a validated incident classification and who authorizes recovery?
11. What privacy retention, notice, access and PIA requirements apply to each deployment context?
12. What independent hardware fail-safe and approval process would be required before any physical output?

These remain open. This document deliberately does not assign arbitrary values.

---

## 16. Current implementation and deployment boundary

The reviewed PROJECT_SCOPE record documents physical camera transport, saved camera profiles, concurrent camera stream workers and per-camera AI preview detections. It also explicitly states that the current project does not yet establish independent live controller pipelines for all cameras, multi-camera fusion, automatic cross-camera identity matching, live emergency-vehicle recognition or public-road signal authority [17].

The present prototype therefore provides useful transport, camera, simulation and observation foundations, but it must not be described as a completed M.E.S.H. multi-intersection controller. The approved WL01–WL12 policies are targets for later implementation and qualification.

The August 2026 TPDM states that traffic signal equipment used in Hong Kong requires Transport Department type approval and identifies the Commissioner for Transport's authority over traffic signals [1]. This project document is not an approval, certification or authorization to install or operate road signals.

---

## 17. Consolidated design judgement

The most defensible M.E.S.H. design is:

- **Safety first:** hard movement, transition, pedestrian and evidence constraints.
- **Fair local control:** owner-approved lexicographic WL01 hierarchy, with waiting urgency and bounded service debt inside the correct tier.
- **Engineering-grounded timing:** TPDM/Webster baseline plus bounded adaptive adjustments.
- **Pedestrian-centred operation:** geometry-based clearance, explicit accessibility assistance and occupancy evidence that can abstain.
- **Verified special priority:** authenticated route-level emergency requests and conditional public-transport preference.
- **Distributed cooperation:** aggregate neighbour information, finite downstream storage and local acceptance/rejection.
- **Uncertainty-aware intelligence:** multi-horizon forecasts, camera calibration, camera-local tracking and conservative same-intersection association.
- **Accountable incidents:** movement-specific protection, operator notification and explicit recovery authorization.
- **Privacy by design:** minimum necessary data, short-lived local tracks, limited retention and auditable access.
- **Evidence-led development:** matched baselines, reproducible seeds, measured parameters and separate software, simulation, hardware and field qualification.

The design is academically defensible as a research and prototype architecture. Its novelty should be argued as the **integration of locally authoritative safety, pedestrian protection, fairness-aware service, coverage-aware perception and advisory network cooperation**, not as the invention of each underlying algorithm. The exact combined system remains to be implemented and experimentally evaluated.

## References

1. Hong Kong Transport Department. (2026). *Transport Planning and Design Manual, Volume 4: Road Traffic Signals*, August 2026 edition. Relevant sections: 1.2–1.3, 2.3–2.5, 3.2.4–3.2.6, 5.6 and 6.2–6.3. [Official PDF](https://www.td.gov.hk/filemanager/en/content_5055/V4_08_2026.pdf).
2. Federal Highway Administration. (2008). *Traffic Signal Timing Manual*, FHWA-HOP-08-024, Chapter 9: Pre-emption and priority. [Official chapter](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm). US operational guidance only; not Hong Kong law.
3. Balke, K., Sunkari, S., Florence, D., Tantillo, M. J., & Lawrence, C. (2023). *Traffic Signal Program Handbook*. FHWA-HOP-23-041. [Official handbook](https://ops.fhwa.dot.gov/publications/fhwahop23041/fhwahop23041.pdf).
4. Varaiya, P. (2013). Max pressure control of a network of signalized intersections. *Transportation Research Part C: Emerging Technologies*, 36, 177–195. [https://doi.org/10.1016/j.trc.2013.08.014](https://doi.org/10.1016/j.trc.2013.08.014).
5. Wu, J., Ghosal, D., Zhang, M., & Chuah, C.-N. (2018). Delay-Based Traffic Signal Control for Throughput Optimality and Fairness at an Isolated Intersection. *IEEE Transactions on Vehicular Technology*, 67(2), 896–909. [https://doi.org/10.1109/TVT.2017.2760820](https://doi.org/10.1109/TVT.2017.2760820).
6. Liu, H., Gayah, V. V., & Levin, M. W. (2024). A max pressure algorithm for traffic signals considering pedestrian queues. *Transportation Research Part C: Emerging Technologies*, 169, 104865. [https://doi.org/10.1016/j.trc.2024.104865](https://doi.org/10.1016/j.trc.2024.104865).
7. Gregoire, J., et al. (2015). Capacity-Aware Backpressure Traffic Signal Control. *IEEE Transactions on Control of Network Systems*, 2(2), 164–173. [https://doi.org/10.1109/TCNS.2014.2378871](https://doi.org/10.1109/TCNS.2014.2378871).
8. *Effect of transit signal priority on bus service reliability*. (2020). *Transportation Research Part B: Methodological*, 132, 2–14. [https://doi.org/10.1016/j.trb.2019.01.016](https://doi.org/10.1016/j.trb.2019.01.016).
9. Chen, Y.-Y., Wang, J.-Y., Lo, S.-C., & Sung, W.-T. (2024). An emergency vehicle traffic signal preemption system considering queue spillbacks along routes and negative impacts on non-priority traffic. *IET Intelligent Transport Systems*, 18(8), 1385–1395. [https://doi.org/10.1049/itr2.12518](https://doi.org/10.1049/itr2.12518).
10. Du, K., Guo, X., Li, L., Song, J., Shi, Q., Hu, M., & Fang, J. (2025). Traffic prediction in time series, spatialtemporal, and OD data: A systematic survey. *Journal of Traffic and Transportation Engineering (English Edition)*, 12(3), 666–700. [https://doi.org/10.1016/j.jtte.2025.03.001](https://doi.org/10.1016/j.jtte.2025.03.001).
11. Ermagun, A., & Levinson, D. (2018). Spatiotemporal traffic forecasting: review and proposed directions. *Transport Reviews*, 38(6), 786–814. [https://doi.org/10.1080/01441647.2018.1442887](https://doi.org/10.1080/01441647.2018.1442887).
12. Amosa, T. I., et al. (2023). Multi-camera multi-object tracking: A review of current trends and future advances. *Neurocomputing*, 552, 126558. [https://doi.org/10.1016/j.neucom.2023.126558](https://doi.org/10.1016/j.neucom.2023.126558).
13. Zhang, Y., et al. (2022). ByteTrack: Multi-Object Tracking by Associating Every Detection Box. *European Conference on Computer Vision*. [https://doi.org/10.1007/978-3-031-20047-2_1](https://doi.org/10.1007/978-3-031-20047-2_1).
14. Federal Highway Administration. (2008). *Surrogate Safety Assessment Model (SSAM) and Validation*, FHWA-HRT-08-051. [TTC/PET definitions](https://www.fhwa.dot.gov/publications/research/safety/08051/02.cfm).
15. Audelo, M., Chou, C.-S., Chen, T., Nichols, A. P., et al. (2014). Empirical Analysis of Controller Event Data to Select Vehicle Detector Fault Triggers. *Transportation Research Record*, 2438(1). [https://doi.org/10.3141/2438-02](https://doi.org/10.3141/2438-02).
16. Office of the Privacy Commissioner for Personal Data, Hong Kong. (2025). *Guidance on the Use of CCTV Surveillance*, October 2025. [Official PDF](https://www.pcpd.org.hk/english/resources_centre/publications/files/guidance_cctv_surveillance.pdf).
17. M.E.S.H. project repository. *PROJECT_SCOPE.md*, reviewed at commit 9833425ad3e5abe910fb7eb07df6711d43162763. [Project scope record](PROJECT_SCOPE.md).
18. Zoabi, R., & Haddad, J. (2026). Enhanced queue-based Max-Pressure traffic signal control. *Transportation Research Part C: Emerging Technologies*, 186, 105538. [https://doi.org/10.1016/j.trc.2026.105538](https://doi.org/10.1016/j.trc.2026.105538).

---

**Document control:** This synthesis clarifies the combined design and its mathematical interfaces. If a candidate equation or interpretation conflicts with the owner-approved wording, WORKING_LOGIC.md controls. If it conflicts with actual code, tests and release state, the repository's current implementation and gates control. No runtime implementation or physical output is authorized by this document.
