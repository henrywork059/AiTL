# M.E.S.H. — developer implementation and verification guide

Source snapshot: main at `1b3c83e71fff71e2bba7767a255f2b7ffe5f8095`, 14 December 2026. This is an integration-oriented navigation aid, not a second roadmap, new API, approved implementation or evidence of qualification. Follow [AGENTS](../AGENTS.md), [PATCH_PLAYBOOK](PATCH_PLAYBOOK.md), [ROADMAP](ROADMAP.md) and the current [VERSION](../VERSION). Work on main only unless explicitly instructed otherwise; do not use, merge or delete existing feature branches.

## 1. Choose a coherent change

Record the roadmap objective and requested outcome; inspect the owning source, contract and nearest regression. Establish an observed failure or testable gap, preserve working behavior, change minimally, and validate both success and failure paths. For WL work, read the approved [WL register](WORKING_LOGIC.md), [LC resolutions](LOGIC_CONFLICT_AUDIT.md) and [implementation sequence](WORKING_LOGIC_IMPLEMENTATION_PLAN.md) before changing an owner. Policy approval is not proof of runtime implementation.

| Change | Existing owner(s), under backend app/services/ | Existing test starting points (scripts/) |
| --- | --- | --- |
| Camera/session lifetime | remote_camera_manager.py, camera_frames.py, observation_identity.py | test_remote_camera_session.py, test_v0559_observation_identity.py |
| Inference and crosswalk observations | multi_camera_inference.py, crosswalk_observations.py | test_v059_global_ai.py, test_v0512_camera_crosswalk.py |
| Experimental tracking | experimental_tracking.py, experimental_tracking_scheduler.py, tracking_calibration.py, tracking_motion_analytics.py | test_ot02_registry_runtime.py, test_tracking_calibration.py, test_tracking_motion_analytics.py |
| Virtual protection | signal_rules.py, crosswalk_signals.py, crosswalk_signal_coordinator.py | test_v0511_crosswalk_signals.py, test_v0514_network_conflicts.py |
| Emergency and network policy | emergency_evidence.py, network_policy_arbiter.py, network_simulation_experiments.py | test_v0551_emergency_interlocks.py, test_network_policy_arbiter.py |
| Junction attribution | traffic_observations.py, junction_network_overview.py | test_v0562_traffic_observations.py, test_junction_network_overview.py |
| Evidence export | master_evidence_export.py | test_master_evidence_export.py |
| UI request lifecycle | frontend src/lib/pollingScope.ts, useSerialPolling.ts, trackingPreviewState.ts | test_v0575_workflow_guards.py |

The list is a navigation aid, not an exhaustive test plan. Read actual test assertions, widen scope for shared dependencies and run required current qualification. Retain [API_CONTRACTS](API_CONTRACTS.md) and [DATA_FORMAT](DATA_FORMAT.md) compatibility.

## 2. Preserve authority across modules

- A frame's source, receive timestamp, dimensions, provenance and acquisition generation must remain coherent. Selection is not acquisition. Retired/stale inference must not revive state.
- Legacy selected-source analytics and the background multi-camera worker are distinct. The latter supplies assigned-camera class observations to independent virtual crosswalk controllers; synchronized Side A/B averaging is not calibrated fusion, physical queue length or crossing clearance.
- Optional tracking remains non-authoritative and default-off. Preserve local ephemeral identity, observed/predicted distinction, explicit unavailable measurements and calibration validity. No cross-intersection person tracking.
- Virtual movement-conflict interlocks and independent local validation take precedence over optimization. LC03 strict eligible emergency priority does not guarantee starvation-free service during continuous emergencies; retain debt and recover eligible ordinary demand. LC17 fallback requires a validated safe classic timing plan plus persistent warning, or protective restrictions where safety cannot be established.
- Isolated experiment results are synthetic unless independently supported otherwise. Do not forward simulator truth as detector evidence or authorize physical outputs.

## 3. Protect local state

| Local default under AI_Traffic_Light | Existing environment override |
| --- | --- |
| config/remote_cameras.json | AITL_REMOTE_CAMERAS |
| config/runtime_settings.json | AITL_RUNTIME_SETTINGS |
| config/zones.json | AITL_ZONE_CONFIG |
| config/crosswalks.json | AITL_CROSSWALKS_CONFIG |
| config/intersections.json | AITL_INTERSECTION_NETWORK |
| config/signal_rules.json | AITL_SIGNAL_RULES |
| datasets/ | AITL_DATASET_DIR |
| outputs/training/ | AITL_TRAINING_OUTPUT_DIR |
| outputs/traffic_history/history.jsonl | AITL_TRAFFIC_HISTORY_PATH |

Verify actual paths in the service constructors. Environment overrides may take precedence over explicit temporary paths. Isolate test processes and fixtures before import/construction; use respect_environment=False only where the actual service supports it. Do not change live settings to make tests pass. Preserve backwards loading, explicit null versus missing fields, domain validation/locks and atomic JSON replacement through app/core/json_store.py where already used. Atomic replacement is not a cross-process transaction.

The reviewed tree contains only config/.gitignore (zones.json, runtime_settings.json, *.tmp). Do not assume other local files are ignored. Check local excludes, tracked/staged paths, and stage only intended files. Never clean local data or commit raw owner imagery, credentials, model weights or datasets. Review shared ignore coverage as a separate maintenance change; no ignore/config code is changed here.

## 4. Evidence and handoff

Record SHA, VERSION/baseline, objective, changed files, exact commands/results, unrun checks, remaining gates and rollback. For experiments record evidence class (measured, executed simulation, estimate, external literature, proposed or illustrative/synthetic), baseline, settings/seeds, sample size, units, uncertainty, provenance and negative/inconclusive results. Keep reserved holdouts and optional research freeze intact. See [LOCAL_TESTING](LOCAL_TESTING.md), [TEST_READY_CHECKLIST](TEST_READY_CHECKLIST.md) and [PATCH_PLAYBOOK](PATCH_PLAYBOOK.md). Full CI is not owner PASS, manual Windows UI/hardware qualification or public-road authority.
