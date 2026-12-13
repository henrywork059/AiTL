# M.E.S.H. — Academic Literature Review and Estimation Framework for WL01–WL12

**Review date:** 13 December 2026  
**Repository baseline reviewed:** `feature/interactive-3d-simulation` at `e90d7e4826c8b481cd63ac6152a07221d7e801fc`  
**Version / accepted baseline:** `0_6_4` / `0_6_4`  
**Scope:** Owner-approved working logic WL01–WL12. WL13–WL15 are outside this review.  
**Status:** Literature-grounded design analysis and candidate mathematical formulations. **Not an implementation specification, numerical parameter approval, experiment result, safety case, or authorization to change runtime behaviour.**

## Subsequent design record (14 December 2026)

The original literature review date, reviewed repository revision and accepted baseline above are retained. The later [LC01–LC18 audit](LOGIC_CONFLICT_AUDIT.md) refines how WL01–WL12 interact; consult it alongside the mathematical design. This cross-reference does not represent a new literature search, selected parameters or implemented behavior.

## Supersession and source currency

The official Transport Department publication page now identifies the **August 2026 edition** of TPDM Volume 4 as current. This revision updates the earlier March 2026 citation and cross-checks the signal-cycle, pedestrian-timing, pedestrian-capacity, coordination and traffic-control passages against the August edition. The TPDM itself says it is a working guidance document and calls for professional judgement and reference to applicable legislation and other guidance; it is not a substitute for site-specific engineering approval.

## 1. Executive assessment

The twelve approved decisions form a coherent direction for a modular, locally safe, multi-intersection traffic-management system. Their strongest academic foundations are:

1. **Traffic signal control is a constrained stochastic scheduling problem.** Queueing theory, signal capacity, delay minimization and network stability provide the mathematical basis for demand-responsive control [1–5].
2. **Efficiency alone is insufficient.** Queue-based and maximum-pressure methods can improve throughput, but delay-based and fairness-aware formulations are needed to avoid systematically disadvantaging low-volume movements [4–7].
3. **Pedestrian service must be modelled explicitly.** Hong Kong's Transport Planning and Design Manual (TPDM), Volume 4, provides local crossing-speed, pedestrian-capacity and intergreen guidance. Recent research also incorporates pedestrian queues into maximum-pressure control [1, 8].
4. **Emergency and public-transport priority are different control problems.** Emergency pre-emption requires verified authority, safe transitions, route context and recovery; transit priority is generally conditional and should minimize unnecessary disruption [2, 9–12].
5. **Network coordination must account for finite downstream storage.** Purely local queue reduction can transfer congestion downstream. Capacity-aware backpressure and local validation support the approved hybrid architecture [5, 13].
6. **Prediction and camera fusion are uncertain estimation problems, not ground truth.** Forecast uncertainty, camera calibration, synchronization, occlusion and data association must be represented explicitly [14–19].
7. **Privacy is a system requirement, not a later documentation exercise.** Hong Kong PCPD guidance calls for necessity/proportionality assessment, a privacy impact assessment, data minimisation, limited retention, transparency and security [20].

**Overall conclusion:** retain the approved WL01–WL12 policy direction. The main refinement needed before implementation is to formalise the hierarchy as a **hard safety-admissibility layer followed by lexicographic service priority**, rather than one unrestricted weighted score. This resolves a potential ambiguity between WL01's priority order and its non-negotiable pedestrian/conflict constraints. The mathematical formulations below are candidate models for validation; they do not silently set the open numerical parameters.

## 2. Review method and evidence limits

This is a targeted narrative review, not a PRISMA systematic review. Sources were selected from:

- Hong Kong Transport Department engineering guidance;
- government traffic-signal manuals and safety research;
- peer-reviewed traffic-control, queueing, forecasting, transit-priority, emergency-response and computer-vision literature;
- Hong Kong privacy guidance.

The review prioritises sources that explain a design mechanism, provide a mathematical model, document operational constraints, or identify limitations. A result from a paper or simulation is not automatically transferable to Hong Kong junctions, the M.E.S.H. camera geometry, the ESP32-CAM/OV2640 platform, or a physical signal controller.

### Evidence classification used here

- **Established engineering guidance:** e.g. TPDM signal timing and pedestrian crossing calculations.
- **Published theoretical result:** e.g. maximum-pressure stability under the assumptions of its queueing model.
- **Published experimental result:** e.g. performance on a named dataset or simulation.
- **Candidate M.E.S.H. formulation:** a mathematical structure proposed here from the literature and approved policy.
- **Unresolved design parameter:** requires local measurements, safety analysis or owner approval.

The literature supports the *reasonableness of the design principles*. It does not prove that M.E.S.H. already implements them or that the combined WL01–WL12 system has been experimentally validated. The FHWA 2023 Traffic Signal Program Handbook frames detection, communications, control and performance monitoring within a systems-engineering process [27]; FHWA's adaptive-signal validation guidance recommends mapping measures of effectiveness to operational objectives such as throughput, queue management and access equity [28].

## 3. Recommended control architecture

The literature suggests separating three kinds of logic that should not be collapsed into a single score.

### Layer A — Safety admissibility and evidence validity

Before selecting a phase, construct the set of actions that are currently permissible:

\[
\mathcal A_{safe}(x_t)=\{a:\text{movement conflicts excluded, required transitions met,}\
\text{pedestrian clearance protected, observations valid, and receiving space safe}\}.
\]

This layer includes the conflict matrix, intergreen/clearance rules, active pedestrian protection, source-health requirements, emergency-request verification and downstream receiving constraints. If safety-critical evidence is unavailable, the affected movement is not made eligible merely because a timer expires or a prediction says that it is probably clear.

This is a **hard constraint**, not a weighted preference. It is consistent with the TPDM's description of signal control as time-sharing right-of-way to reduce conflict points and with its intergreen requirements [1].

### Layer B — Local service arbitration

Only after Layer A has produced a safe action set should the controller apply the owner-approved WL01 order:

1. Incident protection
2. Active pedestrian clearance
3. Verified emergency priority
4. Overdue pedestrian / vehicle demand
5. Vehicle class priority
6. Network cooperation
7. Ordinary local demand
8. Normal timing

A lexicographic policy is preferable to an unrestricted weighted sum:

\[
a_t^*=\operatorname{lexargmax}_{a\in\mathcal A_{safe}(x_t)}
\left(r_1(a),r_2(a),\ldots,r_8(a)\right).
\]

The rank vector represents the approved WL01 hierarchy. Numerical scoring, waiting urgency and service debt may be used to choose **within an eligible tier**, but must not allow a lower-ranked tier to buy its way above a higher-ranked request.

**Interpretation safeguard:** incident protection may constrain or hold a movement; it must not be interpreted as permission to interrupt an already active pedestrian clearance. The safety-admissibility layer remains controlling even though WL01 ranks incident protection first.

### Layer C — Advisory prediction and cooperation

Neighbour information, forecasts, class preference, route preparation and incident advisories can improve the local decision, but they cannot bypass Layers A or B. Every intersection remains independently responsible for its own movement conflict and clearance checks. This structure aligns with decentralised traffic-control research and the approved WL06 design [5, 13].

## 4. Common traffic and performance model

The following definitions can be shared across the working-logic modules.

For movement \(m\), let:

- \(Q_m(k)\): queued vehicles at the beginning of cycle \(k\), vehicles;
- \(A_m(k)\): arrivals during cycle \(k\), vehicles;
- \(s_m\): saturation flow, vehicles/hour;
- \(g_m(k)\): effective green, seconds;
- \(C(k)\): cycle length, seconds;
- \(r_{mn}\): proportion of movement \(m\)'s departures routed to downstream movement/link \(n\).

A basic cycle-level queue equation is:

\[
Q_m(k+1)=\max\left(0, Q_m(k)+A_m(k)
-\frac{s_m g_m(k)}{3600}\right).
\tag{1}
\]

The corresponding average movement capacity is:

\[
c_m(k)=s_m\frac{g_m(k)}{C(k)}.
\tag{2}
\]

Equation (1) is a store-and-forward approximation. It does not describe individual vehicle dynamics, lane-changing, blocking, pedestrian yielding, or spillback unless those are added to the model. The TPDM defines saturation flow and effective green and gives the corresponding capacity relationship [1].

For pedestrian movement \(p\), use a separate queue:

\[
P_p(k+1)=\max\left(0,P_p(k)+A_p^{ped}(k)-S_p^{ped}(k)\right),
\tag{3}
\]

where \(P_p\) is waiting pedestrians and \(S_p^{ped}\) is the number served during the cycle. Do not convert a pedestrian count into vehicle-equivalent demand and then lose the separate pedestrian waiting-time and clearance requirements.

### Core performance measures

\[
\bar W_m=\frac{1}{N_m}\sum_{i=1}^{N_m}
(t_{i,depart}-t_{i,arrive})
\tag{4}
\]

is mean waiting/delay for a consistently defined movement cohort. Also report the 95th-percentile and maximum wait; a mean alone can hide starvation.

\[
X=\frac{N_{depart}}{T}
\tag{5}
\]

is throughput over observation period \(T\), with explicit units (vehicles/hour, pedestrians/hour, or persons/hour). Do not mix those units.

A useful service-fairness measure is Jain's index over movement-level service ratios \(u_m\):

\[
J_f=\frac{(\sum_{m=1}^{M}u_m)^2}
{M\sum_{m=1}^{M}u_m^2},\qquad 0<J_f\leq1.
\tag{6}
\]

Here \(u_m\) should be a clearly defined served-demand ratio, not an arbitrary mixture of vehicle counts and pedestrian counts. Report it alongside absolute delay, queue length and maximum wait; a high fairness index does not by itself mean the system is safe or efficient.

## 5. WL01–WL12 literature review and candidate estimation equations

## WL01 — Balanced fairness: priority hierarchy

### Academic rationale

The traffic-signal-control literature commonly optimises average delay, queue length or throughput. Eom and Kim's review of the intersection traffic signal control problem documents the diversity of objectives, constraints and algorithms, and notes that traffic demand, road-user types and operational constraints interact stochastically [4].

Varaiya's maximum-pressure controller provides a strong throughput-oriented network-control foundation, but the paper also discusses modifications such as minimum green and weighted queues [5]. Wu et al. show why queue length alone is not a sufficient fairness measure: a low-volume lane can have a small queue and still experience excessive delay. Their delay-based backpressure formulation improves delay fairness while retaining throughput optimality under its model assumptions [6]. Li et al. likewise compare minimum-queue, min-max and proportional-fair real-time signal control and demonstrate the trade-off between mean delay and the distribution of delay [7].

These results support the M.E.S.H. decision to keep a ranked priority structure and explicitly protect overdue demand. They do **not** establish the exact WL01 ordering as a universal standard; that ordering is an owner-selected policy.

### Candidate formulation

Use the safe action set from Layer A and select lexicographically according to the approved WL01 hierarchy:

\[
a_t^*=\operatorname{lexargmax}_{a\in\mathcal A_{safe}(x_t)}
(r_{incident},r_{ped-clear},r_{emergency},r_{overdue},
r_{class},r_{network},r_{local},r_{normal}).
\tag{7}
\]

Within the overdue-demand tier, a movement score may combine relative waiting and demand:

\[
S_m^{overdue}=\alpha_w\,\psi(W_m)
+\alpha_q\,\frac{Q_m}{\widehat c_m+\epsilon},
\tag{8}
\]

where \(\psi\) is a bounded, monotonic waiting function, \(\widehat c_m\) is estimated service capacity, and the coefficients remain unselected.

### Estimation requirements

Estimate queue and waiting time from source-qualified observations and/or validated controller events. Distinguish a detected object from a confirmed queue member. If the queue boundary, movement assignment or observation freshness is uncertain, retain an uncertainty/unavailable state.

### Design judgement

**Retain WL01.** Do not implement it as a single weighted sum across all eight ranks. The priority hierarchy should be auditable, and a low-priority movement must never win by accumulating an arbitrarily large numerical weight.

---

## WL02 — Hybrid adaptive signal timing

### Academic rationale

The Hong Kong TPDM provides a locally relevant baseline. For isolated signals under approximately constant mean demand and random arrivals, it gives Webster's optimum cycle estimate:

\[
C_o=\frac{1.5L+5}{1-Y},
\qquad Y=\sum_p y_p,
\qquad y_p=\frac{q_p}{s_p}.
\tag{9}
\]

Here \(L\) is total lost time per cycle, \(q_p\) is the critical approach flow and \(s_p\) its saturation flow. The TPDM gives effective green splits proportional to critical flow factors:

\[
g_p=\frac{y_p}{Y}(C-L).
\tag{10}
\]

These are planning/timing baselines, not a complete adaptive policy. The TPDM warns that pedestrian minimums can dictate green times and distort ordinary split calculations; it also gives a 90-second maximum operating cycle for new junction designs and recommends shorter cycles where pedestrian flows are high [1]. Those local constraints matter more to M.E.S.H. than importing a foreign cycle formula without adjustment.

The TPDM's discussion of SCOOT is also relevant: frequent small adjustments can follow demand changes without abrupt signal-timing jumps [1]. This supports the approved hybrid approach—ranked rules remain authoritative while timing changes are bounded and stability-checked.

### Candidate formulation

For each feasible phase \(p\), compute a demand-pressure measure. A queue-based max-pressure form is:

\[
P_p=\sum_{m\in p}s_m
\left(Q_m-\sum_n r_{mn}Q_n\right).
\tag{11}
\]

This weights upstream demand by saturation flow and downstream queues by turning proportions. Liu, Gayah and Levin extend maximum-pressure control to include pedestrian queues, showing why pedestrian demand should be explicitly represented rather than ignored by a vehicle-only pressure calculation [8].

A bounded timing update can be posed as:

\[
\mathbf g^{k+1}=
\arg\max_{\mathbf g\in\mathcal G_{safe}}
\left[
\sum_p P_p g_p
-\lambda_g\|\mathbf g-\mathbf g^k\|_2^2
\right],
\tag{12}
\]

subject to:

\[
g_{p,min}\leq g_p\leq g_{p,max},\quad
\sum_p g_p=C-L,\quad
|g_p-g_p^k|\leq\Delta_g,
\tag{13}
\]

and all pedestrian, phase-sequence, intergreen and conflict constraints. \(\mathcal G_{safe}\) must include the local safety constraints; the optimisation cannot shorten mandatory clearance.

### Estimation requirements

- Estimate approach demand \(q_p\) and saturation flow \(s_p\) separately; do not equate detector counts with demand during upstream starvation.
- Estimate queues, arrivals, turning proportions and downstream storage.
- Use measured saturation flow at critical sites where practical; the TPDM explicitly recommends measurement for critical cases [1].
- Evaluate stability under demand surges, detector errors, low-volume approaches and oversaturation.

### Design judgement

**Retain WL02.** Use Webster/TPDM for an initial timing reference and a bounded responsive controller for adaptation. Do not claim Webster's equation is itself an adaptive controller or apply it near saturation without qualification.

---

## WL03 — Comprehensive pedestrian protection

### Academic rationale

The Hong Kong TPDM Volume 4 is the primary local reference. It states that pedestrian green plus flashing-green time should permit crossing at the assumed walking speed. It generally uses **1.2 m/s** for measured crossing distance and says a longer flashing-green period using **0.9 m/s** may be considered for elderly people, people with disabilities or exceptionally heavy pedestrian flows. It also requires consideration of safe refuges and checking the pedestrian intergreen [1].

The minimum geometric clearance estimate is:

\[
T_{cross}=\frac{D_{cross}}{v_{design}}.
\tag{14}
\]

For a crossing without a usable refuge, \(D_{cross}\) must cover the full relevant crossing. With a refuge, each separately signalled carriageway is assessed according to the TPDM geometry and applicable requirements. The green and flashing-green intervals must be designed consistently with the local signal sequence; the equation is not permission to shorten an existing required interval.

The TPDM also gives an empirical pedestrian-capacity check:

\[
PC=K\times GTP\times W,
\qquad
GTP=\frac{G_{ped}+F_{ped}}{C},
\qquad K=1900\;\text{ped/m/hour},
\tag{15}
\]

where \(W\) is crossing width in metres and \(PC\) is estimated pedestrian capacity in pedestrians/hour [1]. This is a capacity check, not a substitute for the crossing-clearance calculation.

Recent maximum-pressure research includes pedestrian queues and analyses pedestrian/vehicle stability and measurement error [8]. It supports treating pedestrian demand as a first-class queue, but not replacing physical clearance requirements with a learned occupancy score.

### Candidate estimation model

Maintain three distinct pedestrian evidence variables:

- \(P_p\): estimated waiting demand;
- \(O_p\in\{occupied, verified\ clear, unknown\}\): crossing occupancy state;
- \(A_p\): explicit accessibility-assistance request, where available.

A vision-based expected waiting count may be represented as:

\[
\widehat P_p=\sum_j
P(\text{person }j\text{ belongs to waiting region }p\mid z_j).
\tag{16}
\]

This is an estimator, not a guaranteed count. It requires annotated validation for the actual camera view and region semantics.

The controller should retain the required pedestrian timing and, if the crossing is still occupied or its occupancy evidence is unknown, withhold conflicting release. A timer reaching zero is not proof of clearance.

### Estimation requirements

Validate crosswalk geometry, kerb-to-kerb distance, refuge dimensions, camera coverage, occlusion, crowded conditions, slower walking and the timing of people entering near the end of the walk interval. Explicit assistance must not be inferred from a person's appearance or movement.

### Design judgement

**Retain WL03.** It is strongly supported by local engineering guidance. Treat occupancy sensing as additional protection and demand estimation—not as a substitute for the minimum pedestrian timing. The unknown state must remain distinct from verified clear.

---

## WL04 — Dynamic emergency corridor

### Academic rationale

FHWA distinguishes emergency **pre-emption**, which interrupts normal signal sequencing, from ordinary signal **priority**, which makes bounded adjustments while maintaining more of the normal operation [2, 10]. The FHWA handbook explains that pre-emption can disrupt pedestrian service, coordination and normal phasing, and is generally reserved for situations where exclusive right-of-way is justified [10].

Route-based emergency pre-emption research estimates feasible green windows along a selected route and considers both emergency-vehicle delay and effects on ordinary traffic [11]. More recent work explicitly includes queue spillback along the route and recovery of non-priority traffic after the emergency vehicle passes [12]. This supports M.E.S.H.'s staged corridor preparation and deferred-demand recovery.

### Candidate estimation model

For a verified route \(R=(1,\ldots,n)\), estimate arrival at intersection \(i\):

\[
\widehat T_i^{arr}=t_0+
\sum_{\ell=1}^{i}\frac{d_\ell}{\widehat v_\ell}
+\sum_{j<i}\widehat T_j^{delay}.
\tag{17}
\]

The route request should carry an uncertainty interval:

\[
T_i^{arr}\in
[\widehat T_i^{arr}-\delta_i^{-},
\widehat T_i^{arr}+\delta_i^{+}].
\tag{18}
\]

The interval is used to prepare a feasible window, not to assume the vehicle has arrived. Each intersection independently validates the request, route, freshness, local conflict state, active pedestrian clearance and receiving capacity.

A candidate system-level evaluation objective is:

\[
\min\;\left(
T_{EV},\;
\sum_{m\ne EV}N_mW_m,\;
\sum_i Spillback_i
\right),
\tag{19}
\]

subject to the hard safety constraints. This is a multi-objective formulation; it should not be collapsed into arbitrary weights until the trade-offs are measured and approved.

### Estimation requirements

Use an authenticated and explicitly authorized route request, a short-lived request/event identifier, measured route geometry, ETA uncertainty and local queue estimates. An ephemeral route-request identifier is not a persistent vehicle identity and must not become cross-intersection object tracking.

### Design judgement

**Retain WL04.** The staged route concept is supported. Authentication, request freshness, competing requests, queue-clearance timing and recovery remain essential unresolved design gates. Vehicle class detection alone is not emergency verification.

---

## WL05 — Context-aware vehicle-class priority

### Academic rationale

The FHWA signal-timing manual explains that transit priority can improve passenger mobility while limiting disruption to other traffic; it distinguishes this from emergency pre-emption [2]. Research on conditional transit signal priority finds that requesting priority only when it improves bus reliability can reduce unnecessary priority requests while improving reliability [9]. This supports M.E.S.H.'s conditional preference based on lateness/service context rather than vehicle class alone.

The Hong Kong TPDM uses passenger-car-unit (PCU) factors for capacity calculations, including a through-bus/coach factor. Such factors represent approximate effects on saturation flow; they are **not** passenger occupancy counts and do not establish a social-priority entitlement [1].

### Candidate eligibility and benefit estimate

For bus \(b\), define predicted schedule lateness:

\[
L_b=\max(0,t_b^{pred}-t_b^{sched}).
\tag{20}
\]

For a headway-based service, define deviation:

\[
E_b^h=\max(0,h_b^{actual}-h_b^{target}).
\tag{21}
\]

A conditional request is eligible only when the service context is verified and the request is expected to improve reliability without violating higher-ranked demand or downstream constraints.

If a validated automatic passenger-count (APC) system provides occupancy \(n_b\), a person-delay benefit estimate may be:

\[
B_b=n_b\,\Delta W_b^{bus}
-\sum_{m\ne b}n_m\,\Delta W_m.
\tag{22}
\]

If passenger occupancy is unavailable, do not substitute a class-based guess for \(n_b\). Use the verified schedule/headway service condition and report passenger-weighted benefit as unavailable.

### Estimation requirements

Verify vehicle class, route/service identity, schedule or headway context, predicted arrival and downstream storage. Separate physical movement constraints—vehicle length, turning radius, acceleration and discharge characteristics—from discretionary preference.

### Design judgement

**Retain WL05.** Conditional priority is better supported than blanket bus priority. Keep overdue demand above class preference. Do not infer passenger count from the bus class or use PCU factors as passenger occupancy.

---

## WL06 — Hybrid cooperative network

### Academic rationale

Varaiya's maximum-pressure work models a signal network as a queueing system and proves stability/throughput properties under stated assumptions when demand lies within the feasible region [5]. The important architectural result is that each intersection can make a local decision using adjacent queue information. This is compatible with M.E.S.H.'s independent local controllers and neighbour cooperation.

However, infinite-queue assumptions are not sufficient for urban streets with finite link storage. Capacity-aware backpressure research shows that finite capacities can cause non-work-conserving behaviour and congestion propagation if downstream storage is ignored [13]. The hybrid local-plus-advisory architecture is therefore more defensible than treating a central optimizer's recommendation as authority. A 2026 enhanced maximum-pressure study also examines turning-ratio estimation, movement saturation flow and shared-lane representation, reinforcing the need to model those details rather than treating each approach as one homogeneous queue [26]. Its simulation results are external literature, not M.E.S.H. evidence.

The Hong Kong TPDM also describes coordinated timing, offsets and computer-based network optimization; it notes that complex multi-route networks require network-level analysis and that local checking remains necessary [1].

### Candidate formulation

For movement/link \(i\rightarrow j\), a capacity-normalised pressure is:

\[
P_{ij}^{CA}=s_{ij}
\left(
\frac{Q_i}{K_i}
-\sum_j r_{ij}\frac{Q_j}{K_j}
\right),
\tag{23}
\]

where \(K_i,K_j\) are finite storage capacities. The phase pressure is the sum over compatible movements:

\[
P_p^{CA}=\sum_{(i,j)\in p}P_{ij}^{CA}.
\tag{24}
\]

This is a candidate capacity-aware pressure structure, not a claim that a specific published controller can be copied without adapting its assumptions.

A movement must additionally satisfy a receiving-space constraint, e.g.:

\[
Q_j+\widehat A_j^{in}\leq K_j-M_j,
\tag{25}
\]

where \(M_j\) is an engineering safety margin. The exact storage and margin estimates require site geometry and validation.

### Estimation requirements

Estimate queue lengths, turning proportions, saturation flows, downstream link storage and observation freshness. Neighbour messages should include timestamp, source/intersection, sequence/version and validity window. Stale, duplicated, reordered or contradictory messages must be rejected.

### Design judgement

**Retain WL06.** Independent local control plus advisory cooperation is academically defensible. Use finite-storage-aware logic and keep the network optimizer advisory. Do not infer measured traffic transfer from a configured topology edge.

---

## WL07 — Multi-horizon adaptive prediction

### Academic rationale

Short-term traffic forecasting reviews identify scope, input-data preparation, output variables and modelling method as interdependent design choices [14]. Spatial-temporal reviews find that spatial dependence can improve forecasts, especially under congestion and longer horizons, but also warn that the assumed relationships between links may be unrealistic or incomplete [15]. A 2025 systematic survey of nearly 350 traffic-prediction studies further identifies data quality, methodology and transferability as major issues [16].

This supports combining current observations, short/medium-term forecasts and aggregate historical patterns. It also supports M.E.S.H.'s requirement to separate forecasts from observations and preserve uncertainty.

### Candidate state-space formulation

Let \(x_t\) contain movement-level queue, arrival-rate and downstream-state estimates:

\[
x_{t+1}=Fx_t+Bu_t+w_t,\qquad
y_t=Hx_t+v_t,
\tag{26}
\]

where \(w_t\) and \(v_t\) represent process and observation error. A Kalman-style prediction/correction step is:

\[
\widehat x_{t|t-1}=F\widehat x_{t-1|t-1}+Bu_{t-1},
\tag{27}
\]

\[
e_t=y_t-H\widehat x_{t|t-1},
\qquad
\widehat x_{t|t}=\widehat x_{t|t-1}+K_te_t.
\tag{28}
\]

The covariance update tracks uncertainty:

\[
P_{t|t-1}=FP_{t-1|t-1}F^T+Q_w.
\tag{29}
\]

For horizon \(h\), publish both a forecast and its uncertainty, e.g. \((\widehat Q_{t+h},\sigma_{t+h})\). The controller must not treat a point forecast as an observation. If uncertainty or input freshness exceeds a validated limit, abstain and use only sufficient fresh local evidence.

### Estimation requirements

Use time-ordered, source-qualified traffic data; compare against simple baselines such as persistence and historical averages. Validate by time-separated and location-separated splits to prevent leakage. Report MAE/RMSE and interval coverage by horizon, demand regime and movement. Include incidents and unusual demand as distribution-shift tests.

### Design judgement

**Retain WL07.** Multi-horizon prediction is justified, but forecasting is an advisory estimator. No forecast should change the priority hierarchy or safety rules.

---

## WL08 — Adaptive fairness with service debt

### Academic rationale

Queue-only maximum-pressure methods can favour high-volume movements and leave small queues waiting disproportionately long. Delay-based backpressure research addresses this problem while retaining throughput properties under its assumptions [6]. Earlier real-time signal-control research also compares min-max and proportional fairness and shows that mean-delay optimisation can hide unequal delay distributions [7]. Network-level work on finite queue capacity further identifies a trade-off between throughput, delay and service fairness [17].

This supports M.E.S.H.'s movement-level service-debt concept. The precise debt update below is a proposed M.E.S.H. mechanism, not a formula established by those papers.

### Candidate debt estimator

Let \(D_m(k)\) be bounded service debt for movement \(m\). Let \(U_m(k)\) represent normalized eligible demand deferred during the cycle and \(R_m(k)\in[0,1]\) represent the fraction of the accumulated unmet demand actually served:

\[
D_m(k+1)=
\operatorname{clip}_{[0,D_{max}]}
\left(D_m(k)+\eta_d U_m(k)-\eta_s R_m(k)\right).
\tag{30}
\]

Partial service gives partial credit; unserved demand remains represented by debt. Within a common priority tier, a candidate fairness score is:

\[
F_m(k)=\alpha_w\psi(W_m(k))+\alpha_dD_m(k).
\tag{31}
\]

The debt is keyed to a movement/service class, not an individual vehicle or person. It must be bounded, auditable and recoverable after higher-priority events.

### Estimation requirements

Measure time spent eligible-but-deferred, service actually delivered, demand remaining after partial service and the effect of debt on maximum and 95th-percentile waits. Test debt accumulation under emergency/incident interruption and its recovery afterwards.

### Design judgement

**Retain WL08, with a proof obligation.** Bounded debt does not automatically prove starvation freedom. A formal guarantee requires assumptions about feasible demand, bounded higher-priority interruption and minimum service opportunity. If those assumptions are not satisfied, report a conditional fairness property rather than claiming a universal maximum-wait guarantee.

---

## WL09 — Context-aware cooperative incident response

### Academic rationale

Incident detection and prediction are spatiotemporal decisions under uncertainty. Mukhopadhyay et al.'s review identifies incident prediction, incident detection, resource allocation and dispatch as related but distinct emergency-management processes [18]. FHWA's Surrogate Safety Assessment Model defines time-to-collision (TTC) and post-encroachment time (PET) as surrogate conflict measures derived from trajectories [19].

These measures can identify potentially critical interactions, but they do not prove that a collision occurred, establish injury severity or provide a complete incident classification. TTC is based on assumed future motion; PET describes temporal separation at a conflict point. Their interpretation depends on trajectory quality and conflict geometry.

### Candidate conflict indicators

For two road users with predicted occupied regions \(\mathcal O_1(t)\) and \(\mathcal O_2(t)\), a general predicted time-to-conflict is:

\[
TTC=\inf\{\tau>0:
\mathcal O_1(t+\tau)\cap\mathcal O_2(t+\tau)\ne\varnothing\}.
\tag{32}
\]

For a defined conflict area, post-encroachment time is:

\[
PET=t_{2,enter}-t_{1,exit}.
\tag{33}
\]

A simple same-path constant-velocity approximation is \(TTC=d_{rel}/v_{closing}\) when closing speed is positive. This approximation should not be applied blindly to crossing paths, turning movements or uncertain trajectories.

### Candidate evidence model

Maintain distinct states:

- **Suspected:** one or more indicators suggest a possible hazard;
- **Validated:** independently sufficient evidence supports an incident classification under a reviewed protocol;
- **Unavailable:** evidence is missing, stale, contradictory or outside the validated operating domain.

A risk estimate may combine TTC/PET, deceleration, spatial context and source uncertainty, but numerical thresholds and severity mapping require annotated local validation. Near-miss prediction remains advisory as approved in WL09. Operator notification and movement-specific protection must be separated from claims about injury or emergency-service dispatch.

### Design judgement

**Retain WL09.** Use surrogate safety measures for screening and trend analysis, not as a direct injury classifier. Preserve the operator role and explicit recovery authorization.

---

## WL10 — Coverage-aware graceful degradation

### Academic rationale

Adaptive signal control depends on reliable detector data. Research on detector fault triggers shows why stuck-on/stuck-off or otherwise faulty detection can corrupt adaptive green allocation and should be detected explicitly [21]. The Hong Kong TPDM's description of area traffic control includes fault monitoring and notes that responsive systems depend heavily on detector data and maintenance [1].

This supports WL10's principle that the controller must isolate faulty sources and only continue functions whose required evidence remains independently valid.

### Candidate source-validity model

For camera/source \(c\), define:

\[
V_c(t)=
I[age_c(t)\leq\tau_c]\,
I[generation_c=generation_{current}]\,
I[calibration_c=valid]\,
I[health_c=good].
\tag{34}
\]

Here \(age_c(t)=t-t_c\). A movement's validated coverage can be represented by:

\[
E_m(t)=\sum_c a_{cm}V_c(t),
\tag{35}
\]

where \(a_{cm}\) indicates whether source \(c\) covers the relevant physical region of movement \(m\). The minimum required coverage \(R_m\) is movement-specific and must be validated. A camera count alone does not establish independent redundancy.

If \(E_m<R_m\), the observation state is **unknown/insufficient**, not zero occupancy. Recovery requires new post-fault frames and revalidation of freshness, generation, calibration, synchronization and coverage.

### Design judgement

**Retain WL10.** The source-health model should be per movement, not merely per camera. A software fallback must not be described as a hardware fail-safe; the safe physical fault response requires a separate engineering design and authorization.

---

## WL11 — Coverage-aware multi-camera fusion

### Academic rationale

Multi-camera pedestrian research identifies overlapping fields of view, calibration error, self-occlusion and ground-plane mapping as major fusion challenges [17]. Camera calibration research also shows that metric speed estimation is sensitive to calibration quality and scale estimation [22]. A configured camera list is therefore not a geometric coverage model.

The proposed staged approach—independent per-camera observations, validated calibration/synchronization, then short-lived local association—is consistent with the literature and avoids hiding disagreement by averaging raw counts.

### Candidate geometric projection

For a ground-plane point \(p_c=(u,v,1)^T\) in camera \(c\), map to a common reference plane using a calibrated homography:

\[
\widetilde X_c=H_cp_c,
\qquad
X_c=\left(
\frac{\widetilde X_{c,1}}{\widetilde X_{c,3}},
\frac{\widetilde X_{c,2}}{\widetilde X_{c,3}}
\right).
\tag{36}
\]

Use the pedestrian footpoint/ground-contact estimate rather than the centre of a bounding box when estimating ground position. The homography assumes a suitable planar road/crossing surface; ramps, kerbs, elevation changes and non-planar scenes need separate treatment.

If location covariance is available:

\[
\Sigma_{X,c}=J_c\Sigma_{p,c}J_c^T+\Sigma_{cal,c},
\tag{37}
\]

where \(J_c\) is the projection Jacobian and \(\Sigma_{cal,c}\) represents calibration uncertainty.

A cross-camera association gate can use Mahalanobis distance:

\[
d^2=(X_a-X_b)^T(\Sigma_{X,a}+\Sigma_{X,b})^{-1}(X_a-X_b).
\tag{38}
\]

If calibration, synchronization or the association gate is invalid, retain the observations separately and expose disagreement. A covariance-weighted fused location is only defensible when the observations are compatible and their error dependence is understood:

\[
\widehat X=
(\Sigma_a^{-1}+\Sigma_b^{-1})^{-1}
(\Sigma_a^{-1}X_a+\Sigma_b^{-1}X_b).
\tag{39}
\]

Do not use this formula if the errors are strongly correlated or the calibration uncertainty has been omitted. Do not average per-camera pedestrian counts as a substitute for object-level deduplication.

### Design judgement

**Retain WL11.** Calibration, synchronization, overlap mapping and explicit abstention are prerequisites, not optional refinements. Fusion must remain subordinate to WL03 and WL10.

---

## WL12 — Intersection-local intelligent tracking

### Academic rationale

Tracking-by-detection methods associate detections over time and estimate object state. ByteTrack uses a two-stage association process that also considers lower-confidence detections, helping recover objects under occlusion and reduce fragmented tracks [23]. Multi-camera tracking remains more difficult because it introduces cross-view association, appearance variation, camera motion and occlusion [24].

M.E.S.H.'s camera-local-first sequence is therefore sensible: it avoids introducing cross-view association before local lifecycle, calibration and observation validity are established. The project's existing scope document confirms that the current prototype has selected-source tracking and per-camera preview detections, but does not yet establish concurrent multi-camera tracking, calibrated fusion or cross-camera identity matching [25].

### Candidate camera-local state estimator

For a locally tracked road user, use a state such as:

\[
x_t=[X_t,Y_t,V_{X,t},V_{Y,t}]^T.
\]

Under a constant-velocity model:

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
\tag{40}
\]

A Kalman update can combine the predicted state with a new calibrated measurement. Data association should use a gated cost combining motion consistency and detection geometry; it should not rely on facial recognition or persistent personal appearance identity.

Calibrated speed is estimated by:

\[
\widehat v_t=
\frac{\|X_t-X_{t-\Delta t}\|}{\Delta t}.
\tag{41}
\]

Equation (41) is meaningful only if the coordinates are metric, the camera calibration is valid, timestamps are trustworthy, and the track association is correct. Pixel displacement alone is not speed in metres/second [22].

### Observed versus predicted state

Every track output should explicitly distinguish:

- observed position/velocity from the latest valid detection;
- predicted state between observations;
- stale/occluded/retired state;
- unavailable state after source or calibration invalidation.

Track expiry is resource/lifecycle management. A track disappearing, timing out or being predicted outside a polygon is **not** proof that a crossing is clear.

### Privacy judgement

The absence of facial recognition and cross-intersection identity does not automatically mean that temporary video tracking is outside privacy law. PCPD guidance states that CCTV involving identifiable individuals may involve personal data, calls for necessity/proportionality assessment and a privacy impact assessment, and says individual tracking functions need strong justification [20]. M.E.S.H. should therefore minimise image retention, keep local track identifiers short-lived, avoid re-identification features, restrict access, document purposes and retention, and assess notice/PDPO obligations before any real deployment.

### Design judgement

**Retain WL12.** Camera-local tracking before same-intersection association is the correct dependency order. The tracking pipeline must preserve uncertainty and provenance, and must never become a clearance authority.

## 6. Estimation and calibration plan

The equations above are structural models, not ready-to-use parameter values. Parameters should be estimated in the following order.

### 6.1 Geometry and signal timing

1. Survey lane groups, conflict points, crosswalk lengths, refuge locations, stop lines, link lengths and downstream storage.
2. Determine the applicable Hong Kong signal sequence, minimum green, intergreen and pedestrian timings using the current TPDM and qualified traffic-engineering review.
3. Estimate saturation flows from measured discharge where feasible; record vehicle mix, lane width, grade, turning geometry, bus-stop effects and observation period.
4. Compute baseline \(Y\), \(L\), cycle estimate and green split using TPDM equations. Check the TPDM's cycle and pedestrian requirements before considering adaptive adjustments.
5. Keep a separate safety constraint set; never infer it from the fitted optimisation objective.

### 6.2 Demand and queue estimation

1. Define movement-specific detection/queue polygons and their semantic roles.
2. Annotate representative footage or synthetic scenarios by movement, road-user type, queue membership, crossing occupancy and occlusion.
3. Estimate queue count error, missed detections, false positives and uncertainty by lighting, density, weather and camera view.
4. Compare vision-derived queues against independent manual counts or a trusted simulator's ground truth.
5. Retain unknown/partial status when the evidence cannot support a count.

### 6.3 Prediction

1. Start with persistence, rolling average and historical-average baselines.
2. Train/evaluate more complex models only after data provenance, temporal splitting and leakage controls are established.
3. Report error by forecast horizon and demand regime.
4. Calibrate prediction intervals; a nominal 90% interval should be tested for approximately 90% empirical coverage on a held-out sample.
5. Withdraw forecasts when the input state is stale, out of distribution or insufficiently certain.

### 6.4 Camera calibration and fusion

1. Establish the camera intrinsic/extrinsic calibration and metric ground-plane mapping.
2. Record calibration residuals and uncertainty, not only a successful/failed flag.
3. Validate camera clock offset and frame age.
4. Define physically visible/overlapping regions using the actual junction geometry.
5. Measure association precision/recall and false-merge/false-split rates.
6. Invalidate the calibration and associated tracks after camera movement, resolution/crop changes or source replacement until revalidated.

### 6.5 Fairness and service debt

1. Record arrival, eligibility, service start/end, partial service and deferral for each movement.
2. Estimate debt update rates from controlled matched scenarios; do not tune on a single seed.
3. Compare average, 95th-percentile and maximum wait, movement service ratios, debt trajectory and phase switching frequency.
4. Test asymmetric and oversaturated demand, plus repeated high-priority interruptions.
5. State the assumptions under which non-starvation can be guaranteed. Do not claim an unconditional maximum-wait bound from a bounded debt variable alone.

## 7. Evaluation design and equations

Every future WL qualification should use matched scenario seeds and identical demand, geometry, initial queues and signal constraints for the compared controllers.

| Evaluation dimension | Suggested measure | Equation / definition |
|---|---|---|
| Mean vehicle delay | Average time lost | Equation (4), vehicle cohort only |
| Pedestrian delay | Average pedestrian wait | Same form as (4), pedestrian cohort |
| Tail fairness | 95th-percentile and maximum wait | Empirical quantiles |
| Throughput | Departures per unit time | Equation (5), by road-user type |
| Queue | Mean, maximum and time-integral | \(\sum_k Q_m(k)\Delta t\), vehicle-seconds |
| Fairness | Jain's service-ratio index | Equation (6), plus max wait |
| Pedestrian protection | False-clear and missed-occupancy rate | \(N_{false-clear}/N_{occupied\ windows}\) |
| Emergency response | Route travel time and intersection delay | Actual simulated/observed route timestamps |
| Spillback | Blocked receiving time / total observation time | Define link storage and blocked condition |
| Forecast | MAE/RMSE and interval coverage | By horizon and demand regime |
| Fusion | False merge, false split, duplicate/missed count | Ground-truth annotated overlap |
| Tracking | MOTA/IDF1/HOTA or task-specific measures | Per camera and per intersection |
| Incident advisory | Precision, recall, false alarms/hour, detection latency | Against reviewed incident/conflict annotations |
| Degradation | Fault detection and safe recovery time | Fault-injection timestamps and interlock outcomes |
| Privacy | Raw-frame retention, access events, track lifetime | Auditable system logs |

### Required baselines

- **B0 — Fixed-time:** current reproducible fixed-time settings.
- **B1 — Local adaptive:** adaptive control without neighbour recommendations.
- **B2 — Cooperative advisory:** local adaptive control with validated neighbour information.
- **B3 — Full policy candidate:** only after its individual dependencies are qualified.

For each run record code SHA, configuration, simulator/version, seed, number of replications, demand profile, vehicle/pedestrian mix, weather/visibility assumptions, measurement units and data provenance. Use multiple independent seeds and report confidence intervals. Map each metric to a stated operational objective, following the objective-to-measure approach in FHWA adaptive-signal validation guidance [28]. Preserve negative and null results.

**Safety-critical outcome:** report any conflicting movement, false clearance, stale-request acceptance, unsafe receiving-road release, or failed degraded-mode response as a distinct failure—not something that can be averaged away by lower delay.

## 8. Design risks and decisions that remain open

| Topic | Review finding | Required treatment |
|---|---|---|
| WL01 hierarchy | Strong policy structure, but a flat score could violate priority ordering. | Implement a hard safety filter, then lexicographic priority. |
| WL02 timing | Webster/TPDM provide a baseline, not an adaptive law. | Use bounded updates and preserve minimum/maximum/intergreen constraints. |
| WL03 pedestrians | Local TPDM provides 1.2 m/s and allows 0.9 m/s for slower/accessible conditions. | Keep geometry-based timing; occupancy is an additional hold/verification signal. |
| WL04 emergency | Route preparation is supported, but stale/unauthenticated requests and spillback are serious risks. | Validate request authority and route at each local controller; define recovery. |
| WL05 classes | Conditional TSP has evidence; class-only priority does not. | Verify lateness/headway and downstream capacity; never infer passenger load. |
| WL06 network | Distributed control is supported, but finite storage changes the stability problem. | Include downstream storage and retain local authority. |
| WL07 prediction | Spatial-temporal forecasting is useful but sensitive to data quality and transferability. | Calibrate uncertainty and abstain under drift or stale input. |
| WL08 fairness | Service debt is a reasonable design extension, not a proven guarantee. | Prove conditional non-starvation or describe it as a heuristic. |
| WL09 incidents | TTC/PET are surrogate conflict measures, not injury or incident-severity labels. | Keep near-miss advisory; use reviewed evidence and authorized recovery. |
| WL10 degradation | Availability must not override evidence sufficiency. | Use per-movement coverage and source-generation validity; separate software fallback from hardware fail-safe. |
| WL11 fusion | Calibration and synchronization errors can create false matches. | Preserve source observations, uncertainty and abstention. |
| WL12 tracking | Local tracking is a sensible prerequisite, but track loss is not clearance. | Separate prediction from observation; minimise and justify personal-data processing. |

### Additional unresolved engineering parameters

No values should be silently selected for:

- queue thresholds, saturation-flow calibration and timing-update cadence;
- pedestrian occupancy evidence and the temporal/coverage criteria for verified clear;
- emergency authentication, request expiry, route validation and arbitration;
- transit priority eligibility and the source of passenger occupancy;
- finite link storage and spillback margins;
- forecast horizons, uncertainty and drift limits;
- service-debt accumulation, service credit, cap and recovery;
- incident validation and protective-action authorization;
- camera health/freshness, calibration residual and synchronization limits;
- multi-camera association gate, confidence, track lifetime and privacy retention.

These require local geometry, measured data, source contracts, fault analysis and a documented safety argument.

## 9. Current M.E.S.H. implementation boundary

The repository's current project-scope record describes multiple camera streams and per-camera preview detections, but explicitly states that it does not yet establish independent live controller pipelines for all cameras, multi-camera fusion, automatic cross-camera identity matching, live emergency recognition or public-road signal authority [25]. The current TPDM edition also states that signal equipment used in Hong Kong requires Transport Department type approval and identifies the Commissioner for Transport's authority over traffic signals [1]. Existing tracking is selected-source based; preview detections are not validated fused occupancy. The literature review does not change those implementation facts.

This report therefore records **academic justification and candidate estimation models only**. It does not qualify WL01–WL12, complete the OT workstream, alter the runtime, activate physical outputs, promote a version or change the accepted baseline.

## 10. References

1. Hong Kong Transport Department. (2026). *Transport Planning and Design Manual, Volume 4: Road Traffic Signals*, August 2026 edition. Particularly §§2.3–2.6, 3.2.5, 5.6 and 6.3. [Official PDF](https://www.td.gov.hk/filemanager/en/content_5055/V4_08_2026.pdf).
2. Federal Highway Administration. (2008). *Traffic Signal Timing Manual*, FHWA-HOP-08-024. [Chapter 2: Policy and priorities](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter2.htm); [Chapter 3: User characteristics and demand](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter3.htm); [Chapter 5: Phase intervals](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter5.htm); [Chapter 9: Pre-emption and priority](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm).
3. Federal Highway Administration. (2023). *Traffic Signal Program Handbook*, FHWA-HOP-23-041. [Official handbook](https://ops.fhwa.dot.gov/publications/fhwahop23041/fhwahop23041.pdf).
4. Eom, M., & Kim, B.-I. (2020). The traffic signal control problem for intersections: a review. *European Transport Research Review*, 12, 50. [https://doi.org/10.1186/s12544-020-00440-8](https://doi.org/10.1186/s12544-020-00440-8).
5. Varaiya, P. (2013). Max pressure control of a network of signalized intersections. *Transportation Research Part C: Emerging Technologies*, 36, 177–195. [https://doi.org/10.1016/j.trc.2013.08.014](https://doi.org/10.1016/j.trc.2013.08.014).
6. Wu, J., Ghosal, D., Zhang, M., & Chuah, C.-N. (2018). Delay-Based Traffic Signal Control for Throughput Optimality and Fairness at an Isolated Intersection. *IEEE Transactions on Vehicular Technology*, 67(2), 896–909. [https://doi.org/10.1109/TVT.2017.2760820](https://doi.org/10.1109/TVT.2017.2760820).
7. Li, H., Maxemchuk, N., Gu, Y., & Zhang, G. (2012). Fair Allocation of Delays in the Real-Time Control of an Autonomous Traffic Signal. Transportation Research Board Annual Meeting, paper 12-1688. [Author-hosted paper](https://www.ee.columbia.edu/~nick/EE6778/TRB_TrafficLight.pdf).
8. Liu, H., Gayah, V. V., & Levin, M. W. (2024). A max pressure algorithm for traffic signals considering pedestrian queues. *Transportation Research Part C: Emerging Technologies*, 169, 104865. [https://doi.org/10.1016/j.trc.2024.104865](https://doi.org/10.1016/j.trc.2024.104865).
9. *Effect of transit signal priority on bus service reliability*. (2020). *Transportation Research Part B: Methodological*, 132, 2–14. [https://doi.org/10.1016/j.trb.2019.01.016](https://doi.org/10.1016/j.trb.2019.01.016).
10. Federal Highway Administration. (2008). *Traffic Signal Timing Manual*, Chapter 9: Pre-emption and priority. [Official chapter](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter9.htm).
11. Mu, H., Song, Y., & Liu, L. (2018). Route-Based Signal Preemption Control of Emergency Vehicle. *Journal of Control Science and Engineering*, 2018, 1024382. [https://doi.org/10.1155/2018/1024382](https://doi.org/10.1155/2018/1024382).
12. Chen, Y.-Y., Wang, J.-Y., Lo, S.-C., & Sung, W.-T. (2024). An emergency vehicle traffic signal preemption system considering queue spillbacks along routes and negative impacts on non-priority traffic. *IET Intelligent Transport Systems*, 18(8), 1385–1395. [https://doi.org/10.1049/itr2.12518](https://doi.org/10.1049/itr2.12518).
13. Gregoire, J., et al. (2015). Capacity-Aware Backpressure Traffic Signal Control. *IEEE Transactions on Control of Network Systems*, 2(2), 164–173. [https://doi.org/10.1109/TCNS.2014.2378871](https://doi.org/10.1109/TCNS.2014.2378871).
14. Soon, K. L., Chan, R. K. C., Lim, J. M.-Y., & Parthiban, R. (2023). Short-term traffic forecasting model: prevailing trends and guidelines. *Transportation Safety and Environment*, 5(3), tdac058. [https://doi.org/10.1093/tse/tdac058](https://doi.org/10.1093/tse/tdac058).
15. Ermagun, A., & Levinson, D. (2018). Spatiotemporal traffic forecasting: review and proposed directions. *Transport Reviews*, 38(6), 786–814. [https://doi.org/10.1080/01441647.2018.1442887](https://doi.org/10.1080/01441647.2018.1442887).
16. Du, K., Guo, X., Li, L., Song, J., Shi, Q., Hu, M., & Fang, J. (2025). Traffic prediction in time series, spatialtemporal, and OD data: A systematic survey. *Journal of Traffic and Transportation Engineering (English Edition)*, 12(3), 666–700. [https://doi.org/10.1016/j.jtte.2025.03.001](https://doi.org/10.1016/j.jtte.2025.03.001).
17. Cui, S., Xue, Y., Gao, K., Wang, K., Yu, B., & Qu, X. (2024). Delay-throughput tradeoffs for signalized networks with finite queue capacity. *Transportation Research Part B: Methodological*, 180, 102876. [https://doi.org/10.1016/j.trb.2023.102876](https://doi.org/10.1016/j.trb.2023.102876).
18. Mukhopadhyay, A., Pettet, G., Vazirizade, S. M., Lu, D., Jaimes, A., El Said, S., Baroud, H., Vorobeychik, Y., Kochenderfer, M., & Dubey, A. (2022). A Review of Incident Prediction, Resource Allocation, and Dispatch Models for Emergency Management. *Accident Analysis & Prevention*, 166, 106501. [https://doi.org/10.1016/j.aap.2021.106501](https://doi.org/10.1016/j.aap.2021.106501).
19. Federal Highway Administration. (2008). *Surrogate Safety Assessment Model (SSAM) and Validation*, FHWA-HRT-08-051. [TTC/PET definitions](https://www.fhwa.dot.gov/publications/research/safety/08051/02.cfm).
20. Office of the Privacy Commissioner for Personal Data, Hong Kong. (2025). *Guidance on the Use of CCTV Surveillance*, October 2025. [Official PDF](https://www.pcpd.org.hk/english/resources_centre/publications/files/guidance_cctv_surveillance.pdf).
21. Audelo, M., Chou, C.-S., Chen, T., Nichols, A. P., et al. (2014). Empirical Analysis of Controller Event Data to Select Vehicle Detector Fault Triggers. *Transportation Research Record*, 2438(1). [https://doi.org/10.3141/2438-02](https://doi.org/10.3141/2438-02).
22. Revaud, J., & Humenberger, M. (2021). Robust Automatic Monocular Vehicle Speed Estimation for Traffic Surveillance. *Proceedings of ICCV 2021*. [Open-access paper](https://openaccess.thecvf.com/content/ICCV2021/papers/Revaud_Robust_Automatic_Monocular_Vehicle_Speed_Estimation_for_Traffic_Surveillance_ICCV_2021_paper.pdf).
23. Zhang, Y., Sun, P., Jiang, Y., Yu, D., Weng, F., Yuan, Z., Luo, P., Liu, W., & Wang, X. (2022). ByteTrack: Multi-Object Tracking by Associating Every Detection Box. *European Conference on Computer Vision (ECCV)*. [https://doi.org/10.1007/978-3-031-20047-2_1](https://doi.org/10.1007/978-3-031-20047-2_1).
24. Amosa, T. I., Sebastian, P., Izhar, L. I., Ibrahim, O., Ayinla, L. S., Bahashwan, A. A., Bala, A., & Samaila, Y. A. (2023). Multi-camera multi-object tracking: A review of current trends and future advances. *Neurocomputing*, 126558. [https://doi.org/10.1016/j.neucom.2023.126558](https://doi.org/10.1016/j.neucom.2023.126558).
25. M.E.S.H. project repository. *PROJECT_SCOPE.md*, reviewed at commit `e90d7e4826c8b481cd63ac6152a07221d7e801fc`. [Project scope record](PROJECT_SCOPE.md).
26. Zoabi, R., & Haddad, J. (2026). Enhanced queue-based Max-Pressure traffic signal control. *Transportation Research Part C: Emerging Technologies*, 186, 105538. [https://doi.org/10.1016/j.trc.2026.105538](https://doi.org/10.1016/j.trc.2026.105538). Recent work addressing turning-ratio estimation, movement saturation flow and shared lanes; its reported simulation findings are not M.E.S.H. results.
27. Balke, K., Sunkari, S., Florence, D., Tantillo, M. J., & Lawrence, C. (2023). *Traffic Signal Program Handbook*. FHWA-HOP-23-041. [Official handbook](https://ops.fhwa.dot.gov/publications/fhwahop23041/fhwahop23041.pdf).
28. Federal Highway Administration. (2013). *Measures of Effectiveness and Validation Guidance for Adaptive Signal Control Technologies*. FHWA-HOP-13-031. [Official report](https://ops.fhwa.dot.gov/publications/fhwahop13031/index.htm).

## 11. Document status and next research gate

This report supports the approved policy direction and supplies candidate equations for later engineering review. It does not select the unresolved numerical parameters or authorise runtime implementation.

The next technical gate should be a **WP00 source-to-policy audit** against the current feature-branch HEAD, followed by a parameter-identification plan for the local junction geometry and observation system. The audit should map each WL item to its existing service owner, source contract, test coverage, measured/prototype/proposed status and remaining defect. Only then should the team request approval for a specific runtime package.
