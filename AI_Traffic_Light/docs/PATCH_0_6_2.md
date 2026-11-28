# 0_6_2 — Stored simulation experiment provenance (Update 34 / U02)

Candidate `0_6_2`; previous version `0_6_1`; passed baseline `0_6_1`; owner PASS pending. Development branch only. Starts from fully qualified stable main `b5f00cedf6fef933db36fbe31243ec5c5d198755` ([promotion CI 46159936511](https://github.com/henrywork059/AiTL/actions/runs/46159936511), PASS).

## Small functional scope

- Selected stored experiment now shows profile, density, duration, seed, sample interval, recorded demand model and scope note on every results tab. Expand the identity details for run ID, creation time, movement step, geometry, native demand-match flag and digest.
- Display unrecorded optional metadata as “Not recorded”; never substitute editable draft settings or infer native equivalence from older records. Identity gate still hides provenance and export actions on unavailable selection/deletion. Preserve actual API values and stored results unchanged.
- Extend the existing Windows browser synthetic fixture to test historical/missing and protected-slot metadata, raw-samples tab persistence, selection failure/recovery, draft independence and deletion. Existing CSS wraps metadata; no new dependency, data schema, experiment calculation, renderer, hardware or control change.

## Qualification and limits

Exact candidate standard and Windows browser CI required. Tests added, not yet executed on this revision at publication. Synthetic fixture only. Update 34 remains in progress; unified analytics and network comparisons remain open. Legacy default, saved data, S04 migration gates, negative evidence, six reserved holdouts, safety and physical restrictions unchanged. Optional research frozen. No other update started.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1" -SkipUpdate
````

Expected label: `0_6_2 Candidate`. Open Simulation Lab, choose a saved run, inspect provenance on Summary and Raw samples, change the next-run seed without changing stored provenance, select another run and expand details. Older records with absent optional fields should show “Not recorded”. Do not delete actual saved evidence to test failure. Explicit owner PASS is required before promotion.
