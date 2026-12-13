# 0_6_5 — Owner-accepted stable release

Stable release `0_6_5`; previous version `0_6_4`; passed baseline `0_6_5`.

On 13 December 2026 the owner explicitly authorized stable promotion of `0_6_5`. The accepted main candidate HEAD `84e66909817a86fae37f18afb963d49891edf291` passed [post-merge CI 49099683536](https://github.com/henrywork059/AiTL/actions/runs/49099683536); [PR #15](https://github.com/henrywork059/AiTL/pull/15) passed [PR CI 49099326776](https://github.com/henrywork059/AiTL/actions/runs/49099326776), and PR #16 integrated the approved working-logic documentation. The post-merge run passed backend/frontend, seeded-network producer and independent verifier, aggregate checks and CI01/CI03 advisory checks.

This is a release-metadata promotion only. Owner acceptance is explicit authorization, not an independently observed owner Windows/ESP test. Prior Windows software/browser trials remain evidence at their recorded implementation revisions. OT00–OT09 accuracy, reference-PC performance, stress/endurance, native migration, physical qualification, research freeze and all safety gates remain open or unchanged as applicable. Legacy simulator/tracker defaults and opt-in experimental tracking are preserved; no physical-output authority, field-performance claim, or public-road actuation is granted. Exact promotion-commit CI is separate and must be checked.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_5 Stable`. Check default and explicitly opt-in preview, camera/model switching, network comparison/export, keyboard and narrow layouts. Keep physical outputs disabled.

---

## Historical candidate record (before consolidation and promotion)

The following preserves the original candidate evidence and interim blockers as recorded before merge. Its pending release/branch statements are superseded by the stable status above; its experimental and hardware limits remain in force.

### 0_6_5 — UI, experimental tracking and evidence candidate

Candidate `0_6_5`; previous version `0_6_4`; passed baseline `0_6_4`. Explicitly authorized next publishable PC candidate; owner PASS pending. Feature branch only, no main merge or promotion.

## Implementation

- UI00–UI06: existing reversible commits through fda30ac; see UI_REDESIGN_VALIDATION.md for prior full runner and actual screenshot evidence.
- OT02: d913cb7 integrates actual camera registry and shared inference worker with bounded fair latest-frame scheduling and opt-in shadow ByteTrack. Genuine Windows class-separated ByteTrack functional trial passed with synthetic transport/detector input; not accuracy/throughput qualification.
- OT03–OT08: f46c203 adds bounded explicit calibrated mapping, observed-only speed/dwell/role-based queue/discharge, expiring short predictions, same-junction geometry/time association and advisory TTC/PET foundations; existing Preview and Traffic Analytics read-only presentation. Original control/flow data remains unchanged. No optional dependencies are imported into default tracker operation.
- Updates 34/38: 5890f1d adds seven-policy stored network comparison presentation and bounded metadata-only combined evidence ZIP. Existing CSV/ZIP consumers preserved; unknown measurements stay unavailable, uploaded endurance remains supplied_unverified.
- CI05A evidence reconciled at 13f23a37. No CI05B–D activation. Main history synchronized into feature at 0b425d00 without source-tree change.

## Checks actually run before candidate qualification

Focused calibration, motion/roles/association/conflict, combined evidence FastAPI integrity/privacy/budget and registry/shared-worker regressions passed. Frontend typecheck, data-access/preview-state guards and trial TypeScript/build passed. Network comparison browser workflow passed 1440/600/420 px. Tracking browser workflow passed the same sizes: delayed source responses, model/stale rejection, disabled legacy parity, distinct predicted paths and analytics source switching. Screenshots are local runtime evidence under outputs/tracking-ui and outputs/autonomous-update34, not source archive content. Exact full candidate qualification is recorded separately after execution.

## Limits and required acceptance

OT00–OT09 full qualification remains open: representative authorized labelled tracking data, measured speed/behaviour/association/conflict accuracy, fixed target-PC resource/performance criteria, 60-minute stress/eight-hour endurance, and separately authorized physical tests. Synthetic fixtures do not satisfy these gates. Operators must revalidate calibration after movement or backend restart; local generation counters cannot prove the camera has not moved. Declared uncertainty and fit residuals are not verified physical accuracy. Physical queue length is null; observed contact span is not vehicle length. Association is ephemeral advisory, not verified persistent global identity; predicted conflicts are not observed events.

Updates 13/14 physical lighting/speaker contracts, 28/32 migration/resource acceptance, 33/37 trusted trained-model workflow and owner evaluation, 35 authorized bench integration, 38 actual endurance and 39 owner prototype acceptance remain blocked or unqualified. Preserve 29/39 numbered delivery accounting. Six reserved holdouts and research freeze unchanged. No public-road authority, actuation, default simulator/tracker migration or owner acceptance is implied.

## Owner workflow

Run scripts/update_test_run.ps1 -SkipUpdate from the committed feature branch; inspect normal/default and explicit opt-in preview, camera/model switching, network comparison/export, keyboard/narrow layouts and error/unknown measurements. Optional calibration requires deliberately supplied reference points and bounds; do not invent physical values. Revert individual feature commits or leave optional tracking off for rollback. Owner alone accepts/promotes; passed baseline stays `0_6_4`.


### Executed local candidate qualification — 13 December 2026

Exact implementation/release HEAD `f6a05617` passed the full owner Windows runner with `-SkipUpdate`: compile, structure/version and runner preflight, all 163 discovered regressions, frontend typecheck/build, clean tracked tree and live backend smoke reporting 0_6_5. Unchanged installed dependencies were reused with both dependency hints set to 0; no refresh/install was performed. Frontend data-access/preview admission guards and trial TypeScript/build passed separately. Complete Windows browser trial passed existing workspaces, real pointer/form workflows, actual WebGL context/lifecycle, production integration/rollback, native illustrative fixture, and new network/tracking workflows at 1440/600/420 px. This is software/synthetic evidence, not actual native-engine/field or owner acceptance.

Final genuine Windows ByteTrack registry/scheduler trial also passed with synthetic detector inputs; no accuracy/performance qualification.

Seeded producer and independent verifier passed: 12 matched cases, 36 primary metric rows, 96 fairness rows, 732 timeline samples and 43 hashed archive members. Evidence retains higher synthetic pedestrian waits in every busy/light case and three of four normal cases; it makes no efficacy claim. Logs: local repository-root outputs/candidate-0_6_5-{runner,browser,seeded}.log. Runtime artifacts are preserved locally and excluded from source commits.

Push/remote CI pending: pre-push fetch revealed unexpected feature movement to dee72cc0 (two GUI_PLAN-only commits). No overwrite, force push or automatic branch consolidation. Explicit user decision requested under the pasted brief's stop-on-unexpected-remote-movement rule. Owner acceptance, main merge, baseline promotion and all unqualified OT/native/resource/endurance/hardware gates remain open.
