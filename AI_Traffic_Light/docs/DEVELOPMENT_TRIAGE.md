# M.E.S.H. — development triage and recovery index

Purpose: isolate common failure classes and route them to the existing owner before changing code. This is a troubleshooting aid, not a parallel issue tracker; authoritative open work stays in [ROADMAP](ROADMAP.md), release evidence in patch records, and diagnostics in [DEBUGGING_AND_LOGGING](DEBUGGING_AND_LOGGING.md).

## First checks (repository root, PowerShell)

For configuration mismatches, inaccessible state or test writes, first resolve the actual path and environment precedence using [RUNTIME_STATE_GUIDE](RUNTIME_STATE_GUIDE.md). Do not assume runtime paths are ignored by Git.

```powershell
git status --short
git branch --show-current
git log -1 --oneline
git fetch origin
git branch -r
Get-Content .\AI_Traffic_Light\VERSION
```

Fetching changes remote-tracking refs, not working files. Check for local work, intended target and unexpected remote movement before pull/push; do not reset or clean. For normal owner validation of main, use the project runner as documented in [LOCAL_TESTING](LOCAL_TESTING.md). Only use -SkipUpdate for a deliberately selected clean candidate or already updated checkout.

| Symptom | Establish first | Owner / safe next action |
| --- | --- | --- |
| UI visible but API unreachable | Check live backend readiness and port ownership | Run standard updater; use verified AiTL process diagnostics, not a blanket process kill. |
| Dependency lock or occupied 8000/5173 | File/process owner and parent/child identity | Stop only verified project servers normally; refresh dependencies only if needed. |
| Camera connects but no fresh image | Source ID, stream start, frame age, last error | Camera diagnostics and registry; connection is not fresh observation. |
| Late result after source/model switch | Generation, timestamps, retired tokens | Inspect observation identity and scheduler guards; do not display stale data as current. |
| Empty track or unknown measurement | Tracking opt-in, calibration scope and freshness | Record unavailable; never use a missing track as clearance. |
| Unsafe virtual movement or missing clearance | Phase trace, conflict map, input validity | Stop affected experiment, preserve logs, prioritize safety regression. No physical actuation. |
| Different simulation results after rerun | Seed, input manifest, phase/config and warm-up | Compare matched cases and independently verify evidence. |
| CI failed | Exact SHA, event, job and failing step | Inspect raw log; do not declare overall PASS from green subjobs. |
| Git branch unexpectedly advances | Current HEAD and intended commit parent | Stop; reconcile with owner. Never force-push. |

The actual Windows recovery from 14 December 2026 is documented in [PATCH_0_6_5](PATCH_0_6_5.md#post-consolidation-owner-windows-validation--14-december-2026-hkt). Proposed FIX maintenance items remain unimplemented; do not treat the recovery as a permanent repair.

## Observed CI01 issue — 14 December 2026

Evidence: [run 49137084356](https://github.com/henrywork059/AiTL/actions/runs/49137084356) at documentation-only commit 343e8e52864f712187557a062335815c8f1bde30, on recreation of the development branch. The backend-frontend, seeded-network and checks jobs passed. CI01 shadow failed in the live event classification/historical replay step (job 151154377845), so the workflow conclusion is failure.

The report records identity.verified=false, live_event_verified=false, mode=full, reasons "unverified event/diff: CalledProcessError" and "no verified changes"; mandatory_missing is empty, historical replay cases matched, and the standard job succeeded. CI03 inputs artifact was not uploaded. These are observed log facts, not a claim of runtime failure or overall CI PASS.

Source inspection: scripts/ci_shadow_classifier.py event_report requires a verified checkout, non-shallow clean tree, and valid push before/after ancestry. The exception path intentionally returns an unverified full-scope report. Its main() returns nonzero if live_event_verified is false. scripts/test_ci_shadow_classifier.py already exercises an all-zero before SHA and expects full classification. The first-push/new-ref before SHA being all-zero is a plausible cause here, but the original event payload was not retrieved, so root cause remains unconfirmed.

### Subsequent CI result — 14 December 2026

Subsequent documentation commit `976732c0b12141c78bd01317066fefd387d7a9da` passed [push CI 49137756439](https://github.com/henrywork059/AiTL/actions/runs/49137756439): backend/frontend, seeded-network, aggregate checks and CI01 shadow all succeeded. The original branch-creation run remains failed; its precise event-identity cause is unconfirmed. This establishes a successful ordinary follow-up push, not repair or qualification of new-ref handling.

### Proposed follow-up (not implemented)

1. Inspect the exact failed event's non-sensitive before/after/checkout identities if available; distinguish new-ref all-zero base from missing history, invalid identity or Git error. Retain the existing redaction policy.
2. Reproduce with a temporary Git repository and a new-ref push fixture. Establish the intended advisory outcome with the owner before altering the gate: an unverifiable event must remain unverified and must not authorize reduced testing or evidence reuse.
3. If a fix is approved, test normal push, PR, branch creation, shallow/dirty/divergent/missing history and mandatory-inventory behavior; keep standard full qualification and release restrictions unchanged.
4. Verify exact subsequent CI and separately preserve the original failed run. A later green run does not retroactively turn this run into PASS.

No CI workflow, classifier, test, runtime, version or release gate is changed by this note. The normal subsequent push passed; retain the new-ref verification investigation as a maintenance item rather than treating the current branch as red. Any future unexplained mandatory CI failure remains a blocker subject to the existing roadmap and owner authorization.
