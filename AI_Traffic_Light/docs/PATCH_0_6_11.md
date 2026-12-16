# 0_6_11 — Bounded SUMO shadow startup catch-up

Candidate `0_6_11`; previous version `0_6_10`; passed baseline `0_6_5`; owner PASS pending. Main only.

Starting main HEAD `f8f780d6830e0bdc8fbaec06972c52c865aaada9`. Owner reported successful application startup, five SUMO dependencies pinned at 1.28.0, shadow starting with 164 legacy steps and no snapshot, then unavailable/backlog_exceeded (generation 2). The existing 100-event limit covers only 20 simulated seconds of 0.2 s native phase batches and also applies during native fixture/child startup. This proves the retirement mechanism, not the underlying native startup latency or engine health.

## Correction

Use a 300-event startup cap (60 simulated seconds) with a 75 s monotonic startup/catch-up deadline. Retain every committed phase batch in FIFO order; keep scene unavailable until the startup queue drains. Preserve the 100-event steady-state cap, mixed-phase all-red handling, failure retirement, generation checks, worker cleanup, and all physical-output prohibitions. Add pending_steps and queue_limit diagnostics, optional projection reason and backend exception logging. No production clock, controller, native dependency or visual model changes. Bounds are engineering choices pending actual PC validation.

## Validation

Added deterministic fake-worker tests covering a blocked factory with more than the normal limit, exact phase sequence, first publication only after catch-up, restoration of running cap, actual running overload, startup deadline and retired projection reason. Checked source transformations and release bundle before commit; connector environment cannot run the repository Python/Windows runtime (network unavailable to local container). Exact new CI and owner acceptance pending. Previous renderer CI [49680202636](https://github.com/henrywork059/AiTL/actions/runs/49680202636) failed in the tracking workflow browser trial with Unavailable button; that separate issue is not corrected here.

## Acceptance

1. Update and launch without routine tests. Open simulation and native preview. Confirm the diagnostic advances from starting to running, with pending_steps draining to zero at publication; verify actual native agents. All five pinned SUMO packages were already present on the owner's PC.
2. If still unavailable, retrieve shadow status including reason, pending_steps, queue_limit and generation, plus the backend worker exception when present. A 75-second startup deadline or the 300-batch startup cap can still retire the shadow. No skipped phase batches, automatic restart, or unbounded queue.
3. Existing steady-state 100-batch overload limit, source isolation, TL-01-R1, vehicle models, and production signal logic remain unchanged. CI and owner visual acceptance remain separate.

```powershell
$env:MESH_SUMO_SHADOW='1'; $env:MESH_SUMO_PROJECTION='1'; $env:MESH_SUMO_NATIVE_EVALUATION='1'; & ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipTests
```
