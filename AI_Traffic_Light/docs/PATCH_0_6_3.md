# 0_6_3 — Paired experiment metric charts (Update 34 / U02)

Candidate `0_6_3`; previous version and passed baseline `0_6_2`; owner PASS pending. Feature branch only. Starts from stable main `64f741b58ebd1f0f269b2aaf7f2b66945ef77b20` ([promotion CI 46164521527](https://github.com/henrywork059/AiTL/actions/runs/46164521527), PASS).

## Small functional scope

- Add compact fixed/adaptive paired bars to the six existing summary metrics, using stored comparison values with a shared zero-origin scale within each metric. The visible values and units remain authoritative; scales differ across metrics. Direction is textual as well as color-coded.
- Zero fixed baseline or unavailable percentage uses the stored absolute difference and an explicit percentage-unavailable note; two zero values have zero bar lengths. Missing/invalid stored comparison does not produce a chart or fabricated zero. No new calculation of experimental outcomes, no change to metric/CSV/API contracts, no data modification or engine changes.
- Extend the existing synthetic experiment workspace browser fixture with coherent fixed/adaptive values, improvement/regression, zero baseline and both zero, missing metric, table value parity, and selection failure/recovery. Synthetic fixture only; not measured traffic performance. No new dependency or hardware changes.

## Qualification

Exact standard/browser CI required; focused regressions added but not yet executed on this revision. Independent screenshot review remains required. Full Update 34 remains open for unified analytics/network comparisons; numbered roadmap remains 29/39. Preserve stable baseline 0_6_2, legacy default, saved data, mandatory S04 migration gates, negative evidence, six reserved holdouts, safety restrictions and research freeze. No other update started.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_3 Candidate`. Open Simulation Lab Summary, compare Fixed and Adaptive values with Waiting & queues and Throughput tabs. Verify zero-baseline comparisons do not show a percentage, missing data does not show zero, and selecting a different run does not retain stale charts. Existing CSV and ZIP export paths unchanged. Explicit owner PASS required before stable promotion.
