# M.E.S.H. — development entrypoint

Status: navigation aid, not a new roadmap or authorization. Use [AGENTS](../AGENTS.md), [PATCH_PLAYBOOK](PATCH_PLAYBOOK.md), [ROADMAP](ROADMAP.md) and [VERSION](../VERSION) as controlling authorities. Read the actual branch and HEAD before editing; the legacy AiTL paths and API identifiers remain unchanged.

## Start each task

1. Establish the requested outcome, permitted branch, exact HEAD, version/accepted baseline, tracked edits and latest relevant CI. Stop on unexpected branch movement. Do not infer acceptance from CI.
2. Locate the applicable numbered roadmap objective/backlog ID, or label the task as maintenance/documentation. Record the blocking dependency and evidence required; don't invent a second development schedule.
3. Read the closest owner, callers, contract and focused regression; trace state ownership before creating a new service. Preserve data, API/error semantics and default behavior.
4. Implement the smallest coherent change, test the success and failure paths, and inspect the resulting diff. Apply the existing publishable-candidate version and owner acceptance rules; documentation-only work leaves VERSION unchanged.
5. Report exact commit, actual test outcomes, unrun checks, remaining gates, rollback and the shortest owner verification. See [EVIDENCE_RECORD_TEMPLATE](EVIDENCE_RECORD_TEMPLATE.md).

## Where to work

Paths below are relative to AI_Traffic_Light. This is a navigation index checked against the 0_6_5 documentation candidate tree on 14 December 2026; names are starting points, not proof of complete ownership. Recheck callers and dependencies before editing.

| Task | Existing backend owner(s), under apps/pc-studio/backend/app/services/ | UI / existing regression entrypoint |
| --- | --- | --- |
| ESP connect, stream, freshness | remote_camera.py, remote_camera_manager.py, camera_tcp_transport.py, camera_frames.py | CameraSourcesPage.tsx; test_remote_camera_session.py, test_remote_camera_multi.py |
| Camera diagnostics | camera_diagnostics.py, camera_diagnostic_dispatch.py | CameraDiagnosticsPage.tsx; test_camera_diagnostics.py |
| Inference and source identity | inference.py, multi_camera_inference.py, observation_identity.py | test_inference_service.py, test_v0559_observation_identity.py, test_v059_global_ai.py |
| Legacy traffic/regions | zones.py, traffic_observations.py, object_tracking.py, crosswalk_observations.py | CrosswalkRegionEditor.tsx, CrosswalksPage.tsx; test_object_tracking_flow.py, test_v0562_traffic_observations.py |
| Experimental tracking | experimental_tracking.py, experimental_tracking_scheduler.py, tracking_calibration.py, tracking_motion_analytics.py | TrackingPresentation.tsx; test_ot02_registry_runtime.py, test_tracking_calibration.py, test_tracking_motion_analytics.py |
| Local protected virtual control | signal_rules.py, crosswalk_signals.py, crosswalk_signal_coordinator.py | TrafficLogicPage.tsx; test_signal_rules_service.py, test_v0511_crosswalk_signals.py, test_v0514_network_conflicts.py |
| Emergency evidence | emergency_evidence.py | test_v0519_emergency_evidence.py, test_v0551_emergency_interlocks.py |
| Network topology | intersection_network.py, junction_network_overview.py | JunctionNetworkPage.tsx; test_intersection_network.py, test_junction_network_overview.py |
| Isolated network policies | network_policy_arbiter.py, network_simulation_experiments.py | NetworkExperimentsPage.tsx; test_network_policy_arbiter.py, test_network_simulation_experiments.py |
| Explainability and export | decision_evidence.py, experiment_evidence_export.py, master_evidence_export.py | test_decision_evidence_network_simulation.py, test_master_evidence_export.py |
| Fake bench output | bench_output.py, bench_lighting.py, bench_speaker.py | test_v0556_bench_output.py, test_v0557_bench_lighting.py, test_v0558_bench_speaker.py |
| Startup and CI | scripts/update_test_run.ps1, scripts/ci_shadow_classifier.py | test_update_test_run_script.py, test_ci_shadow_classifier.py |

Frontend pages/components live under apps/pc-studio/frontend/src; listed regressions live under scripts/. Consult [CODE_STRUCTURE](CODE_STRUCTURE.md), [ARCHITECTURE](ARCHITECTURE.md) and [API_CONTRACTS](API_CONTRACTS.md) for the full boundaries. For changes spanning producers and consumers, use [MODULE_INTEGRATION_GUIDE](MODULE_INTEGRATION_GUIDE.md) to select lifetime, data, safety and failure-path checks.

## Choose the verification scope

| Change | Minimum investigation |
| --- | --- |
| Documentation | Compare exact Git trees, verify paths and links, preserve history and version; retain CI evidence including failures. |
| Local UI | Typecheck/build, focused state/contract regression, keyboard and responsive interaction where relevant; preserve semantic safety state. |
| Source or data lifecycle | Invalid, expired, duplicate, retired and changed-generation inputs; isolation, recovery and backward-compatible persistence. See [RUNTIME_STATE_GUIDE](RUNTIME_STATE_GUIDE.md) for state owners and environment precedence. |
| Signal logic | Focused safety tests plus competing demands, stale evidence, transition, blocked movement and recovery cases; [POLICY_VERIFICATION_MATRIX](POLICY_VERIFICATION_MATRIX.md) is a proposed test aid. |
| Experiment | Matched inputs and seeds, baseline and uncertainty, raw evidence and independent verification; negative results retained. |
| Hardware/migration | Existing roadmap gates, authorized controlled test, reference PC/electrical constraints and rollback; no public-road actuation. |

The table does not replace mandatory suites or give permission to skip tests. When the task crosses owners, widen regression scope. Use [LOCAL_TESTING](LOCAL_TESTING.md) for actual commands, [DEVELOPMENT_TRIAGE](DEVELOPMENT_TRIAGE.md) for failure isolation and [TEST_READY_CHECKLIST](TEST_READY_CHECKLIST.md) for acceptance.
