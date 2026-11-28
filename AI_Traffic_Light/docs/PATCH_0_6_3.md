# 0_6_3 — Owner-accepted stable release

Stable release `0_6_3`; previous version `0_6_2`; passed baseline `0_6_3`.

The owner explicitly accepted candidate 0_6_3 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `d0d97bdf30fc9996c42645e29453c57750133883` passed [candidate closure CI 46165926206](https://github.com/henrywork059/AiTL/actions/runs/46165926206) and [PR CI 46167287401](https://github.com/henrywork059/AiTL/actions/runs/46167287401). [PR #11](https://github.com/henrywork059/AiTL/pull/11) merged as `eb211621c90bbc7813de797feaa22646463a5a52`; Git tree SHA `541afec09bfa25bf04c853efcab2f0e0f4ac44ea` is identical to the accepted candidate tree.

This promotion changes release metadata only. The small Update 34 paired experiment chart and zero-baseline handling scope is software-qualified and owner-accepted; full Update 34 remains open for unified analytics and network comparisons. Implementation and browser CI, independent screenshot inspection and limitations are recorded below. Dedicated narrow experiment screenshot and chart-to-CSV qualification remain outstanding. No new physical qualification, field performance or simulator migration is asserted. Legacy simulator default, saved data, negative evidence, six reserved holdout captures, mandatory S04 gates, deferred research and all physical-output/safety restrictions remain unchanged. Numbered roadmap remains 29/39 delivered, with 10 open rows including two hardware-blocked rows. Exact stable-promotion CI is separate and must be verified on its own SHA.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected release label: `0_6_3 Stable`. In Simulation Lab Summary, verify Fixed and Adaptive chart values against Waiting & queues and Throughput tabs, zero-baseline percentages are unavailable, missing comparisons are not fabricated, and stored run selection does not retain stale charts. Existing CSV and ZIP export paths remain unchanged. Owner acceptance does not independently establish Windows/ESP physical qualification.

---

# Historical 0_6_3 candidate qualification — before stable promotion

Candidate `0_6_3`; previous version and passed baseline `0_6_2`; owner PASS pending. Feature branch only. Starts from stable main `64f741b58ebd1f0f269b2aaf7f2b66945ef77b20` ([promotion CI 46164521527](https://github.com/henrywork059/AiTL/actions/runs/46164521527), PASS).

## Small functional scope

- Add compact fixed/adaptive paired bars to the six existing summary metrics, using stored comparison values with a shared zero-origin scale within each metric. The visible values and units remain authoritative; scales differ across metrics. Direction is textual as well as color-coded.
- Zero fixed baseline or unavailable percentage uses the stored absolute difference and an explicit percentage-unavailable note; two zero values have zero bar lengths. Missing/invalid stored comparison does not produce a chart or fabricated zero. No new calculation of experimental outcomes, no change to metric/CSV/API contracts, no data modification or engine changes.
- Extend the existing synthetic experiment workspace browser fixture with coherent fixed/adaptive values, improvement/regression, zero baseline and both zero, missing metric, table value parity, and selection failure/recovery. Synthetic fixture only; not measured traffic performance. No new dependency or hardware changes.

## Qualification

The small Update 34 paired-metric-chart software scope is qualified and closed at implementation HEAD `495b41b6c263f3b857a7db31a1a012523a863c08`. Exact [standard CI 46165419834](https://github.com/henrywork059/AiTL/actions/runs/46165419834) and [Windows browser CI 46165419827](https://github.com/henrywork059/AiTL/actions/runs/46165419827) passed all steps, including backend offline regressions, seeded network evidence execution and independent verification, dependency audit, TypeScript/build, and real-clock experiment workspace assertions. Independently downloaded [browser artifact 15271611438](https://github.com/henrywork059/AiTL/actions/runs/46165419827/artifacts/15271611438): SHA-256 `c6c9261d434ec6242d1eabfacdb5e4ce87322bd06b1526efccaebb8628527da6` matched GitHub; all 18 ZIP members passed CRC. Actual 1440×1000 experiment PNG SHA-256 `bc885c1a9507b49666bd1489f8a03829652f79d214adf8fd706c5da448cbe576` independently inspected: all six cards visible with labeled values and directions; vehicle wait 4→2 s (-50%), pedestrian wait 4→6 s (+50%, worse), vehicle throughput 2→3/min, pedestrian throughput 0→1/min (absolute delta and percentage unavailable), combined services 2→4/min and both queues active 0→0 s (no bars, no percentage). These are synthetic browser fixture values, not traffic measurements. Each pair has its own scale. Stored-run seed 11 remains distinct from draft seed 25025. Browser assertions passed for chart/table values, zero handling, missing comparison and selection recovery; missing-data state is not depicted in this final screenshot. The interpretation note requires scrolling, the existing demand-model dropdown label is truncated, and no dedicated narrow experiment screenshot or chart-versus-downloaded-CSV visual comparison was retained. Existing CSV/API contracts unchanged; do not infer full analytics/export qualification from this slice. No application-code corrections required. Owner PASS and exact documentation-closure CI remain separate. Full Update 34 remains open for unified analytics/network comparisons; numbered roadmap remains 29/39. Preserve stable baseline 0_6_2, legacy default, saved data, mandatory S04 migration gates, negative evidence, six reserved holdouts, safety restrictions and research freeze. No other update started.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_3 Candidate`. Open Simulation Lab Summary, compare Fixed and Adaptive values with Waiting & queues and Throughput tabs. Verify zero-baseline comparisons do not show a percentage, missing data does not show zero, and selecting a different run does not retain stale charts. Existing CSV and ZIP export paths unchanged. Explicit owner PASS required before stable promotion.
