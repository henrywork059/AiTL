# M.E.S.H. — module integration guide

**Purpose:** a source-oriented bridge between the architecture, API/data contracts, development entrypoint and future WL/LC implementation. This is a navigation and review aid, not a replacement API specification, runtime implementation, safety certification, new roadmap or numerical parameter approval.

**Source snapshot:** reviewed at `7ba5139dc7e8f984fc32fdf2638874d0d5c14413` (14 December 2026; accepted release 0_6_5). Existing contracts and actual source at the authorized target SHA control implementation; recheck before editing. [AGENTS](../AGENTS.md), [ROADMAP](ROADMAP.md), [WORKING_LOGIC](WORKING_LOGIC.md), [LOGIC_CONFLICT_AUDIT](LOGIC_CONFLICT_AUDIT.md) and [WORKING_LOGIC_IMPLEMENTATION_PLAN](WORKING_LOGIC_IMPLEMENTATION_PLAN.md) remain authoritative.

## 1. Separate the existing pathways

```text
ESP / synthetic / external frame
    -> camera registry + immutable observation identity
        -> selected CameraFrameService -> legacy inference/tracking/traffic path
        -> shared background multi-camera inference
            -> source-specific Camera AI Preview
            -> crosswalk_observations -> CrosswalkSignalService
                -> configured virtual movement-conflict coordinator
            -> opt-in experimental tracking -> read-only preview/analytics
    -> dataset capture only via its validated source/mode contract

Isolated network / native evaluation -> experiment storage -> evidence export
```

This is a conceptual ownership map, not a complete call graph. The legacy selected-source traffic observation is not a broadcast observation for other junctions. The background inference worker already forwards current per-camera detections to virtual crosswalk controllers independently of the open UI page. Its synchronized Side A/B regional averages are class-occupancy estimates, not unique physical people/vehicles, calibrated queue length, waiting or crossing roles. Experimental tracking is a separate non-authoritative branch, not an input to occupancy/flow counters or phase grants. Isolated simulator ground truth and experiment outputs never silently become detector observations or physical signal authority.

## 2. Boundary contracts and failure review

| Boundary | Existing owner / relevant contract | Preserve or verify when changing it |
| --- | --- | --- |
| Acquisition to inference | `remote_camera_manager.py`, `camera_frames.py`, `observation_identity.py` | Source, frame number, PC receive time, dimensions, provenance and lifetime generations remain coherent. Selection is not new acquisition. Reject retired/stale results; do not re-stamp cached frames. |
| Background inference to consumers | `multi_camera_inference.py` | One shared worker and current model, independent latest-frame results; registry validation before and after inference. Failed camera, model reload, source/mode retirement or shutdown must not revive old state. |
| Camera detections to virtual crosswalks | `crosswalk_observations.py`, `crosswalk_signals.py` | Validate source/model/freshness and compatible side polygons; retain per-camera signatures and partial/unavailable coverage. Existing averaging and timestamp/skew handling are prototype behavior, not WL11 physical fusion. Numeric placeholders for unavailable role metrics must not be interpreted as measured zero; consult `available_metrics`. |
| Observations to experimental tracking | `experimental_tracking.py`, `experimental_tracking_scheduler.py`, `tracking_calibration.py`, `tracking_motion_analytics.py` | Default-off bounded per-source processing, retire generations, reject duplicate/out-of-order inputs and validate again after computation. Observed/predicted/expired states remain distinct. Calibration/measurement failure is unavailable, not clearance. |
| Legacy traffic to junction overview | `traffic_observations.py`, `junction_network_overview.py` | Attribute only to matched fresh source/junction; old unmapped records remain unknown. A selected-source lifetime check need not require equality to a newer frame that arrives during inference; identity matching at render time is a distinct concern. |
| Virtual signal rules and interlocks | `signal_rules.py`, `crosswalk_signals.py`, `crosswalk_signal_coordinator.py` | Controller owns phase and protected transitions; configured conflicting virtual movements are held, not simultaneously granted. Existing virtual interlock is not a validated road conflict matrix. Preserve active protection and explicit local validation; do not connect any physical output. |
| Emergency and network policy | `emergency_evidence.py`, `network_policy_arbiter.py`, `network_simulation_experiments.py` | Current distinct-frame ambulance evidence is software-only and not authenticated WL04 route authorization. Isolated network arbitration has one overlay owner; its existing pedestrian maximum-wait tier is not proof of complete WL01 overdue pedestrian/vehicle fairness. No direct network green grant. |
| Backend to frontend | `apiClient.ts`, `pollingScope.ts`, `useSerialPolling.ts`, `trackingPreviewState.ts` | Preserve typed envelopes, request IDs and errors. Retire old scope, guard publication after await and avoid overlapping tasks. Displayed frame/track identity and dimensions must agree; distinguish unavailable from zero. |
| Stored experiment to evidence | `decision_evidence.py`, `master_evidence_export.py` | Stored-run IDs and metadata projection only, explicit provenance/units, bounded archive and manifest. Caller-supplied endurance remains unverified; never treat export as qualification. |
| Virtual state to device output | `bench_output.py`, `bench_lighting.py`, `bench_speaker.py` | Existing isolated fake/demo abstractions only. No automatic physical signal, lighting or audio path; separately authorized controlled testing is required. |

Backend filenames are under `apps/pc-studio/backend/app/services/`, frontend filenames above under `apps/pc-studio/frontend/src/lib/`. Consult [ARCHITECTURE](ARCHITECTURE.md), [API_CONTRACTS](API_CONTRACTS.md) and [DATA_FORMAT](DATA_FORMAT.md) for exact interfaces.

## 3. Integration tests to select and extend

These are existing regression entrypoints, not evidence that every future policy assertion is already covered. Inspect each test before relying on it; the mandatory suites and release gates remain controlling.

| Change at seam | Existing regression starting points | Add/verify negative cases as applicable |
| --- | --- | --- |
| Source or worker lifetime | test_v0559_observation_identity.py, test_v0548_observation_invalidation.py, test_v059_global_ai.py | A/B/A source switch; frame replay; retired token; model reload; inference returns after stop. |
| Per-camera crosswalk mapping | test_v0512_camera_crosswalk.py, test_v0511_crosswalk_signals.py | Missing/late/contradictory side, old model, repeated signature, unsupported role; no inference of clearance. |
| Experimental tracker or calibration | test_ot02_registry_runtime.py, test_tracking_calibration.py, test_tracking_motion_analytics.py | Invalid calibration, ambiguous same-junction match, late track, wrong source dimensions, unsupported role and unavailable metric. |
| Virtual protection/emergency | test_v0514_network_conflicts.py, test_v0550_signal_stale_fallback.py, test_v0551_emergency_interlocks.py | Conflicting movement, active pedestrian protection, stale emergency, source loss, recovery and obsolete configuration. |
| Network arbitration | test_network_policy_arbiter.py, test_network_service_request_lifecycle.py | Multiple requests, duplicate/stale advice, blocked receiving link, one owner per tick; future LC reservations and debt tested only after authorized implementation. |
| UI async/data boundary | test_frontend_polling_structure.py, test_v0575_workflow_guards.py | Late response after scope switch, no overlapping request, current error, keyboard/responsive interaction and genuine zero versus unavailable. |
| Evidence integrity | test_master_evidence_export.py, test_seeded_network_batch.py | Missing run, invalid input, provenance mismatch, unverified endurance and preservation of negative results. |

The files live under `scripts/`. See [POLICY_VERIFICATION_MATRIX](POLICY_VERIFICATION_MATRIX.md) for WL01–WL12 and LC01–LC18 target assertions; do not confuse this source inventory with WP00 completion or independently executed verification.

## 4. Change review record

For a cross-module change, record producer and consumer owners, changed interface and unaffected paths, lifetime/coordinate/provenance rules, expected success and failure behavior, existing and new regressions, version/rollback impact, actual evidence and limitations using [EVIDENCE_RECORD_TEMPLATE](EVIDENCE_RECORD_TEMPLATE.md). If ownership or approved policy is ambiguous, resolve it before implementation rather than introducing parallel registries, controllers or schemas. Preserve the stable branch, current defaults, research freeze, numerical-parameter and physical-authorization gates.
