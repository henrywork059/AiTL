# Patch Playbook — fast, low-risk AiTL development

This is the concise execution path for future AiTL patches. `../AGENTS.md` remains mandatory and `VERSION` remains the release-state authority.

## 1. Five-minute preflight

Before editing code, capture these facts:

```text
current version:
status:
previous version:
passed baseline:
requested version change? yes/no
affected owner modules:
affected API/data contracts:
focused regression to add/run:
runtime/user data at risk:
```

Read only what the task needs after the mandatory authority files. Do not sweep the entire repository before every small change.

### Fast path: inspect → patch → verify → push

1. **Confirm once:** read HEAD, `VERSION`, `AGENTS.md` and this playbook. Respect the explicit next-version gate.
2. **Find the owner:** search filenames/symbols first, then open only the owning source or document, its closest focused test, and any directly affected contract. Prefer relevant line ranges and small excerpts over entire folders.
3. **Define a small change set:** state the invariant and expected file list before editing. Reuse existing patterns and preserve untouched content. Do not create parallel implementations or reformat unrelated code.
4. **Make one focused change:** batch independent reads; group related edits; avoid repeated reads of unchanged files and serial one-file commits when an atomic multi-file commit is available.
5. **Validate in layers:** start with changed-file syntax/structure and the closest deterministic regression, then affected integrations. Escalate to broad tests for shared ownership, unclear dependencies or failures; the owner's normal runner remains the acceptance check.
6. **Commit directly:** inspect the intended file manifest/diff, verify remote HEAD has not advanced, atomically commit the release bundle where supported, push without force, and verify new HEAD/version. Do not ask the owner to copy diffs or push when repository write access works.
7. **Hand off concisely:** changed behavior, evidence actually run, required owner test, and unchanged passed baseline.

**Stop rule:** if the owner, dependency boundary and regression are already clear, do not spend further time reading historical docs or unaffected modules. If direct GitHub write fails, report the actual failure without claiming a push.

**Documentation-only path:** edit the responsible guidance and required release bundle; check links, authority rules and version-surface consistency. No app build, camera flash or hardware test is implied by text-only changes.

Use this ownership shortcut:

| Change | Start here |
| --- | --- |
| ESP transport/camera session | device-camera firmware, `remote_camera.py`, `remote_camera_manager.py` |
| selected frame/simulation | `camera_frames.py` |
| junction/source/topology mapping | `intersection_network.py` |
| Junction Network UI projection | `junction_network_overview.py`, `JunctionNetworkPage.tsx` |
| signal policy | `signal_rules.py` |
| isolated network simulation | `network_simulation_experiments.py`, `network_policy_arbiter.py` |
| explanation/evidence | `decision_context.py` / `decision_evidence.py` |
| frontend HTTP | typed API helper + shared API client |
| persistence | owning service + shared atomic JSON helper |

## 2. Decide version before implementation

- If the current candidate is unaccepted and the owner asks to continue/fix/review it, stay on the **same candidate**.
- Increment the patch (`Z`) only when the owner explicitly requests the next patch/version.
- Never change `passed_baseline` without explicit owner acceptance.

For a new candidate, **prepare release metadata first but update root `VERSION` last**. This prevents the repository from temporarily claiming a version whose patch doc/changelog/frontend/current-testing docs do not exist yet.

## 3. Implement in this order

1. **Domain/service behavior** — smallest responsible module.
2. **Focused regression** — prove the new invariant or reproduce/fix the bug.
3. **Thin route/API/type wiring** — only if required.
4. **Frontend page/component wiring** — only if required.
5. **Contract/scope docs** — only responsibilities that changed.
6. **Release bundle** — current candidate files together.
7. **Full owner validation** — one normal runner command.

Do not begin with version/document churn before the implementation shape is known.

When a page/module has become large, extract only clear pure helpers or presentation units. Keep page/domain state with its existing owner; do not split state across abstractions merely to reduce line count.

## 4. Regression rule that saves time

`scripts/update_test_run.ps1` automatically runs every zero-argument `scripts/test_*.py` file except its documented preflight/hardware-only exclusions.

Therefore:

- name ordinary offline regressions `test_<feature>.py`;
- make them deterministic and runnable with no extra arguments;
- test service behavior directly before route/UI structure;
- add a structure/wiring assertion when a feature depends on several files being connected;
- do **not** create a normal `test_*.py` file that unexpectedly requires `--host`, special hardware, credentials or user input.

A focused regression should verify the important semantic claim, not just that a string/file exists.

`scripts/check_structure.py` is the single structural/release-consistency authority. Extend it when durable paths, release surfaces, workflow guards, persistence rules or polling rules change. Do not add another script that independently re-parses `VERSION` and duplicates the same release/document validation.

Cheap repository guards run before dependency refresh. A broken release bundle, stale durable architecture, runner syntax/structure issue, or Python compile error should therefore fail before time is spent on pip/npm work.

## 5. Release bundle — treat it as one unit

When a new candidate is explicitly requested, synchronize these before changing `VERSION`:

```text
docs/PATCH_<new-version>.md
CHANGELOG.md
docs/START_HERE.md
docs/LOCAL_TESTING.md
docs/TEST_READY_CHECKLIST.md
frontend/src/constants/projectVersion.ts
```

Then update:

```text
VERSION
```

Also update only when affected:

```text
docs/API_CONTRACTS.md
docs/ERROR_CODES.md
docs/DATA_FORMAT.md
docs/ARCHITECTURE.md
docs/CODE_STRUCTURE.md
docs/PROJECT_SCOPE.md
docs/ROADMAP.md
docs/PC_STUDIO_FUNCTION_LIST.md
```

If the tool supports an atomic multi-file commit, prefer committing the release bundle atomically. If it does not, keep `VERSION` unchanged until the supporting files are ready and set `VERSION` last.

## 6. Documentation claim check

For every new feature sentence, ask:

```text
Is this implemented, foundation, simulation-only, planned, or out of scope?
What source actually produces this value?
Does more than one camera exist, or does more than one camera feed inference simultaneously?
Is a configured topology link being mistaken for measured movement/cooperation?
Is synthetic/manual evidence being described as AI perception?
```

Put the limitation beside the capability, not several paragraphs later.

## 7. Code-review checklist before handoff

Review changed code for:

- ownership violations / duplicated data models;
- stale state after source switching;
- async polling overlap;
- missing state restoration on failure (`finally` where appropriate);
- filesystem writes that bypass atomic persistence;
- unbounded lists/history/UI growth;
- magic thresholds whose meaning is undocumented;
- compatibility with existing saved config;
- nullable/optional fields that are accidentally normalized into a value;
- source/provenance ambiguity;
- routes containing service logic;
- repeated linear lookups inside hot render/polling loops when an ID/source map would be clearer;
- duplicate validators/tests that enforce the same invariant in separate places;
- release/docs claiming behavior that code does not perform.

For frontend visual editors also check:

- empty/default state;
- unsaved edits vs live polling;
- selection after delete/reset;
- resize/narrow-screen behavior;
- identifiers/long text overflow;
- destructive/reassignment confirmation;
- persistence round-trip;
- whether an explicit `None`/disabled choice actually survives save/reload.

## 8. One owner validation command

For documentation-only work, use the documentation map and update stale current statements while retaining historical evidence. No runtime changes, new candidate or baseline promotion are implied. Confirm the actual target branch and authorization before publishing; never assume a historical branch still exists.

Routine owner validation should use the repository runner rather than an ad-hoc command list:

```powershell
& "W:\Code Project\AiTL Ptoject\AiTL\AI_Traffic_Light\scripts\update_test_run.ps1"
```

The normal command:

1. fast-forwards `main` and reloads the newly pulled runner;
2. runs cheap compile/structure-release/runner guards first;
3. refreshes Python dependencies only when backend requirement manifests changed in that Git update;
4. refreshes frontend dependencies only when `package.json`/`package-lock.json` changed or `node_modules` is missing;
5. auto-runs the offline regression suite;
6. typechecks/builds the frontend;
7. checks tracked-tree cleanliness;
8. safely replaces an old AiTL PC Studio instance;
9. runs live backend smoke and relaunches PC Studio.

Full validation is still performed even when dependency installation is skipped. Only redundant dependency installation is avoided.

For faster routine startup, append `-ChangedTests` to the command. It selects feature-related tests from updated Git files or the latest commit, performs frontend typecheck/build when relevant, and conservatively falls back to the full suite for shared/unknown or dependency changes. Release guards, runner regression and live smoke remain active. Default startup still runs all offline regressions before owner acceptance.

If the local environment is damaged or a dependency was removed manually, force a dependency refresh with:

```powershell
& "W:\Code Project\AiTL Ptoject\AiTL\AI_Traffic_Light\scripts\update_test_run.ps1" -RefreshDependencies
```

Direct `-SkipUpdate` use is deliberately conservative and refreshes dependencies because it has no Git-update manifest hint.

Use individual commands only when debugging a failing stage.

## 9. Handoff format

Keep the handoff short and evidence-based:

```text
Version decision:
Implemented:
Deliberately not implemented:
Automated checks actually run:
Checks not run / owner must run:
Manual acceptance focus:
Passed baseline remains:
```

Never say a test passed unless it actually ran. Never promote the candidate based on agent judgment.

## 10. Owner-approved milestone-sized development batches (2026-11-26)

Group tightly related implementation, integration, regressions and evidence into substantial functional milestones rather than one conversational turn per small fix. Follow the numbered ROADMAP; batching is execution scope, not a replacement schedule. Resolve known failures first, then combine compatible changes with an atomic non-force branch update. Use focused local checks where available and consolidated standard/native/renderer CI on exact HEAD. Keep intermediate commits at the current version; each publishable candidate still increments Z exactly once, and owner PASS alone advances the accepted baseline. Do not bypass migration, safety, provenance, resource or owner acceptance gates to enlarge a batch. Record unresolved blockers and verified evidence explicitly; never claim pending CI or unrun Windows/hardware checks passed. Do not repeatedly ask the owner to trigger small changes when several related changes can be completed together.

## 11. Non-blocking CI execution

CI runs independently on GitHub. Treat it as a qualification dependency, not a reason to suspend all agent work. This execution policy does not change any test selection, workflow trigger, required check, release gate or research authorization.

1. Before pushing, record exact branch/base/head, authorized objective, expected workflows and required evidence. Group coherent changes; do not create extra commits just to keep CI occupied. Check research-sensitive triggers and retain all existing safety, migration and release constraints.
2. After pushing, record the exact tested SHA and available workflow run links/status. If results are pending, select the highest-priority useful work within the authorized scope: resolve known unexpected failures; inspect completed non-reserved artifacts and earlier evidence; review the pushed diff and uncovered invariants; prepare deterministic regressions, documentation and independent changes; then plan remaining authorized work. Do not access frozen research or reserved holdouts, start an unauthorized milestone, or make dependent changes on the assumption that CI passed.
3. Recheck pending CI at meaningful work checkpoints (after a coherent review or preparation batch, before another push, or before declaring qualification). Do not spend the session sleeping, repeatedly polling unchanged status, rerunning healthy jobs, or pushing status-only commits. Prepare work off the live branch until reconciliation where practical; preserve the tested commit and its evidence. No automatic cancellation or superseding of required candidate/release/evidence runs.
4. When CI completes, inspect actual conclusions, relevant logs and required artifacts. Distinguish an explicit authorization BLOCK from a software/test failure only after verifying the intended guard and its placement; BLOCK is never qualification PASS. Unexpected failures take priority. Reconcile prepared work against the latest HEAD; if it moved unexpectedly, stop publication and report the conflict. Use a non-force, expected-head update. Do not transfer PASS to changed inputs or a newer commit; any applicable qualification must bind to the exact tested source.
5. When no safe useful work remains, end with a concise checkpoint: exact SHA, pending/failed/blocked run IDs, completed evidence, next action and remaining constraints. Do not require repeated owner messages for routine checks within an active session. Do not claim ChatGPT can continue unattended after a session ends; completion notifications or recurring monitoring require a separately supported and authorized mechanism. CI itself continues independently.

Track idle status checks, useful work completed during CI, elapsed qualification time and remaining blockers when evaluating efficiency. Do not claim time saved without comparable observed evidence. Pending, missing, canceled, failed, stale or unverified required results remain non-qualifying. Owner PASS, full mandatory testing, explicit release approval, legacy default, research freeze and all safety gates remain mandatory.
