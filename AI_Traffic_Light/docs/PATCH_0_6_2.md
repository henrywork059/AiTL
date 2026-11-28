# 0_6_2 — Owner-accepted stable release

Stable release `0_6_2`; previous version `0_6_1`; passed baseline `0_6_2`.

The owner explicitly accepted candidate 0_6_2 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `fc4547793b431df28d2f8a97d601c88e1ef505f6` passed [candidate closure CI 46161684763](https://github.com/henrywork059/AiTL/actions/runs/46161684763) and [PR CI 46163040714](https://github.com/henrywork059/AiTL/actions/runs/46163040714). [PR #10](https://github.com/henrywork059/AiTL/pull/10) merged as `ea80d3fea0e8c5735bbdf3dc87a71d4e9f552743`; Git tree SHA `93348f0d3dc9b2cc1df8df1df02e51f93950fc83` is identical to the accepted candidate tree.

This promotion changes release metadata only. The small Update 34 stored-run provenance scope is software-qualified and owner-accepted; full Update 34 remains open for unified analytics and network comparisons. Implementation and browser CI, independent screenshot inspection and limitations are recorded below. No new physical qualification, field performance or simulator migration is asserted. Legacy simulator default, saved data, negative evidence, six reserved holdout captures, mandatory S04 gates, deferred research and all physical-output/safety restrictions remain unchanged. Numbered roadmap remains 29/39 delivered, with 10 open rows including two hardware-blocked rows. Exact stable-promotion CI is separate and must be verified on its own SHA.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected release label: `0_6_2 Stable`. In Simulation Lab, verify stored seed and sampling interval stay distinct from next-run settings, inspect expanded provenance and verify older runs display unrecorded fields explicitly. Do not delete actual evidence as a test. Owner acceptance does not independently establish Windows/ESP physical qualification.

---

# Historical 0_6_2 candidate qualification — before stable promotion

Candidate `0_6_2`; previous version `0_6_1`; passed baseline `0_6_1`; owner PASS pending. Development branch only. Starts from fully qualified stable main `b5f00cedf6fef933db36fbe31243ec5c5d198755` ([promotion CI 46159936511](https://github.com/henrywork059/AiTL/actions/runs/46159936511), PASS).

## Small functional scope

- Selected stored experiment now shows profile, density, duration, seed, sample interval, recorded demand model and scope note on every results tab. Expand the identity details for run ID, creation time, movement step, geometry, native demand-match flag and digest.
- Display unrecorded optional metadata as “Not recorded”; never substitute editable draft settings or infer native equivalence from older records. Identity gate still hides provenance and export actions on unavailable selection/deletion. Preserve actual API values and stored results unchanged.
- Extend the existing Windows browser synthetic fixture to test historical/missing and protected-slot metadata, raw-samples tab persistence, selection failure/recovery, draft independence and deletion. Existing CSS wraps metadata; no new dependency, data schema, experiment calculation, renderer, hardware or control change.

## Qualification and limits

Small Update 34 stored-run provenance software scope is qualified and closed at exact implementation HEAD `5618ea33a9008b058ea235f28d5796bd9331d789`. [Standard CI 46161279248](https://github.com/henrywork059/AiTL/actions/runs/46161279248) and [Windows browser CI 46161279313](https://github.com/henrywork059/AiTL/actions/runs/46161279313) passed all steps, including offline regressions, seeded network evidence execution and verification, dependency audit, TypeScript/build, real-clock experiment workspace assertions and the existing 16 experiment operation/selection assertions. [Browser archive 15269726379](https://github.com/henrywork059/AiTL/actions/runs/46161279313/artifacts/15269726379) independently downloaded; SHA-256 `d958a189a9b261d39c45815472ada75588f7e3755b9d84d10dc55fc086996fa7` matched; all 18 ZIP members passed CRC. Independently inspected actual 1440×1000 experiment screenshot (PNG SHA-256 `3f82359c2bb417c7285616549a68645518e4783bdad3ee76009b894ed727479d`): next-run seed 25025 and duration 5 min distinct from selected run_a seed 11 and duration 60 s; sample interval 1 s, demand Not recorded, scope explicitly synthetic and expandable identity details visible; no overlap in the retained desktop view. Expanded protected-slot fields, raw-samples persistence, selection failure/recovery, draft independence and deletion were verified by executed browser assertions, not depicted in the final screenshot. No dedicated narrow experiment screenshot retained; the existing demand-model form text is partially truncated in the desktop screenshot. Screenshot/fixtures are synthetic software evidence, not actual traffic measurements. No actual failure needed correction. Full Update 34 remains open for unified analytics and network comparisons. No application-code changes during closure; candidate 0_6_2 and accepted baseline 0_6_1 unchanged; owner PASS and exact documentation-closure CI remain separate. Synthetic fixture only. Update 34 remains in progress; unified analytics and network comparisons remain open. Legacy default, saved data, S04 migration gates, negative evidence, six reserved holdouts, safety and physical restrictions unchanged. Optional research frozen. No other update started.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_2 Candidate`. Open Simulation Lab, choose a saved run, inspect provenance on Summary and Raw samples, change the next-run seed without changing stored provenance, select another run and expand details. Older records with absent optional fields should show “Not recorded”. Do not delete actual saved evidence to test failure. Explicit owner PASS is required before promotion.
