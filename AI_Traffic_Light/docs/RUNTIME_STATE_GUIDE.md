# M.E.S.H. — runtime state, configuration and test isolation

**Purpose:** keep owner configuration, training material and experimental evidence separate from source code, and avoid accidental state mutation during development. This is a source-checked navigation and troubleshooting aid, not a new configuration schema, sandbox, dependency policy, release gate or permission to change physical outputs.

**Snapshot:** source at `7f184ea22839dd1dc32825e5c42be4b77ae8dd5b`, reviewed 14 December 2026. Recheck the actual authorized target HEAD before editing. [AGENTS](../AGENTS.md), [DATA_FORMAT](DATA_FORMAT.md), [API_CONTRACTS](API_CONTRACTS.md), [PATCH_PLAYBOOK](PATCH_PLAYBOOK.md) and [ROADMAP](ROADMAP.md) remain authoritative.

## 1. Know what is source and what is local state

- Tracked `config/project.default.json` and shared schema definitions are source/defaults; they are not the owner's live saved settings.
- Camera profiles, crossing and network geometry, rules, preferences, logs, captures, labels, models and experiment runs are local runtime/evidence data. Preserve them across normal updates. A configuration file being absent from the tracked tree does not by itself prove that Git will ignore it.
- Existing observation tokens, worker lifetime, phase clocks, cached frames and experiment sessions are runtime state. Reconnection, process restart or file restoration does not prove observation freshness, crossing clearance or safe recovery.
- Never copy private imagery, credentials, identifiable trajectories, local training data, weights or unredacted runtime files into a source patch. Preserve research holdout/freeze rules and existing default-off experimental features.

## 2. Current storage owners

Paths below are relative to `AI_Traffic_Light/`. The owner columns refer to backend services under `apps/pc-studio/backend/app/services/`. Environment variables are existing implementation inputs, not a proposed universal configuration interface.

| State | Default path | Owner / supported override |
| --- | --- | --- |
| Camera registry and saved settings | `config/remote_cameras.json` | `remote_camera_manager.py`; `AITL_REMOTE_CAMERAS` |
| Runtime settings | `config/runtime_settings.json` | `runtime_settings.py`; `AITL_RUNTIME_SETTINGS` |
| Selected-source zones | `config/zones.json` | `zones.py`; `AITL_ZONE_CONFIG` |
| Crosswalk configuration | `config/crosswalks.json` | `crosswalks.py`; `AITL_CROSSWALKS_CONFIG` |
| Intersection/network configuration | `config/intersections.json` | `intersection_network.py`; `AITL_INTERSECTION_NETWORK` |
| Signal-rule configuration | `config/signal_rules.json` | `signal_rules.py`; `AITL_SIGNAL_RULES` when environment overrides are respected |
| Signal decision history | `outputs/signal_rules/decision_history.jsonl` | `signal_rules.py`; separate history-path constructor argument |
| Traffic history | `outputs/traffic_history/history.jsonl` | `traffic_history.py`; `AITL_TRAFFIC_HISTORY_PATH`; interval/retention inputs `AITL_TRAFFIC_HISTORY_INTERVAL_MS`, `AITL_TRAFFIC_HISTORY_MAX_SAMPLES` |
| Captures, labels, managed training dataset | `datasets/` | `dataset_capture.py`, `dataset_labeling.py`, `training.py`; `AITL_DATASET_DIR` |
| Training results and model registry | `outputs/training/` (registry `.aitl_model_registry.json`) | `training.py`, `model_registry.py`; `AITL_TRAINING_OUTPUT_DIR` |
| Stored single-junction / network runs | `outputs/simulation_experiments/` (respectively `exp_*.json` and `netexp_*.json`) | `simulation_experiments.py`, `network_simulation_experiments.py`; explicit storage-root constructor argument |

This is not an exhaustive inventory of generated files. Resolve actual service paths from source and the running environment. Do not confuse a relative path reported by an API with a verified file location.

Most listed environment overrides take precedence over constructor/default paths. An explicit test path therefore does **not** automatically isolate a service when a relevant override exists in the parent environment. Selected owners expose `respect_environment=False`; inspect the actual signature rather than assuming every service supports that argument. Single-junction benchmark and native evaluation code explicitly use isolated configuration/history paths; do not redirect them to the owner's live data. Inspect inherited overrides for every other consumer as well.

## 3. Startup feature flags

| Flag | Existing effect and boundary |
| --- | --- |
| `MESH_EXPERIMENTAL_TRACKING=1` | Enables the optional camera-local experimental tracker; default off; read-only/non-authoritative. |
| `MESH_TRACKING_CALIBRATIONS` | Optional startup calibration JSON path, read by the experimental tracking owner when enabled. Revalidate on changed source/camera or process restart; no automatic physical authority. |
| `MESH_SUMO_SHADOW=1` | Enables the opt-in shadow runtime; not a default-engine replacement. |
| `MESH_SUMO_PROJECTION=1` | Projection option for the enabled shadow runtime in camera-frame startup wiring. |
| `MESH_SUMO_NATIVE_EVALUATION=1` | Enables the isolated native evaluation service; not the legacy production default or a signal controller. |

These flags are read by service constructors/startup wiring; changing a shell variable does not retroactively reconfigure a running backend. Do not enable flags merely to repair an unrelated startup issue. Existing native dependencies, migration gates, research freeze and physical restrictions remain controlling.

## 4. Safe test isolation and persistence changes

1. Inspect the authorized checkout, relevant environment overrides and actual storage owner before running any test that writes data. Use a dedicated test process, temporary directories and synthetic fixtures. Avoid dumping environment values or private paths into shared logs.
2. A service that reads environment configuration at import/constructor time must receive the isolated environment **before** construction/import. Where supported, use explicit temporary paths and disable environment overrides; otherwise isolate the relevant environment for the child process. Do not persist test overrides at machine/user scope or change the live application's settings.
3. Use `app/core/json_store.py` for atomic JSON writes where already owned by the domain. It writes a unique adjacent temporary file, flushes/fsyncs and replaces the destination; in-process replacement is serialized and transient Windows permission failures retried. It is not a cross-process transaction, a schema validator, or protection against a lost read-modify-write update. Preserve domain-level validation/locks and stable error mapping.
4. For schema changes, retain old-file loading, explicit null versus absent-field semantics, unknown provenance, source assignment, default behavior and atomic failure handling. Test malformed/unreadable input, interrupted write, stale state, duplicate identifiers, failed delete, reload and rollback as appropriate. Never silently replace unreadable owner data with a blank file.
5. Compare expected written files with the actual temporary output. Record exact path class, test outcome and evidence hash where relevant, without committing owner data. A green source/CI test does not prove local backup, migration or physical qualification.

Existing regression starting points under `scripts/`: `test_atomic_json_store.py`, `test_runtime_settings_logs.py`, `test_crosswalks_service.py`, `test_intersection_network.py`, `test_dataset_capture_delete.py`, `test_dataset_labeling_service.py`, `test_model_registry_service.py`, `test_training_service.py`, `test_tracking_calibration.py`, `test_master_evidence_export.py`. Several construct services in temporary directories; inspect their environment handling and actual assertions before relying on them. Do not claim this inventory independently qualifies isolation of all tests.

## 5. Git protection and a detected documentation risk

At the reviewed Git tree, the only tracked `.gitignore` is `AI_Traffic_Light/config/.gitignore`, listing `zones.json`, `runtime_settings.json` and `*.tmp`. No shared tracked root ignore rules were found for the other listed local paths. Owner-side global excludes or `.git/info/exclude` may exist, but were not accessible and cannot be assumed. Therefore the earlier description of all runtime configuration as "ignored" is not a verified repository-wide guarantee.

From repository root, these read-only commands help inspect actual local behavior:

```powershell
git status --short --untracked-files=normal
git check-ignore -v -- AI_Traffic_Light/config/intersections.json AI_Traffic_Light/config/crosswalks.json AI_Traffic_Light/config/remote_cameras.json AI_Traffic_Light/config/signal_rules.json
git diff --cached --name-only
```

No output for a path from `git check-ignore` does not prove it is safe to commit; inspect tracked/untracked status and the relevant exclude rules. Use explicit intended staging/file manifests; never stage all files indiscriminately or clean/reset local data to obtain a tidy checkout. Normal source updates and `-SkipUpdate` do not provide filesystem sandboxing.

**Proposed maintenance, not implemented:** independently review shared ignore rules for generated runtime/config/output/dependency files while preserving tracked defaults and legitimate research metadata. Test on a disposable checkout and verify that no tracked or local owner data are removed. This document does not change ignore files or authorize a code/config patch. If unexpected user data is staged or tracked, stop and preserve it; obtain an appropriate recovery decision before altering history.

## 6. Handoff when local state is affected

Record the owning module, current schema/defaults, affected path class, environment precedence, compatibility and rollback test, whether the live service was touched, and the actual evidence/limitations in [EVIDENCE_RECORD_TEMPLATE](EVIDENCE_RECORD_TEMPLATE.md). For wider integration, use [MODULE_INTEGRATION_GUIDE](MODULE_INTEGRATION_GUIDE.md); for diagnosis use [DEVELOPMENT_TRIAGE](DEVELOPMENT_TRIAGE.md). The ordinary Windows runner and owner acceptance remain separate from isolated developer testing.
