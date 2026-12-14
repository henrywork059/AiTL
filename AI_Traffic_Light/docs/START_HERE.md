# 0_6_5 — Owner-accepted stable release

Stable release `0_6_5`; previous version `0_6_4`; passed baseline `0_6_5`.

On 13 December 2026 the owner explicitly authorized stable promotion of `0_6_5`. The accepted main candidate HEAD `84e66909817a86fae37f18afb963d49891edf291` passed [post-merge CI 49099683536](https://github.com/henrywork059/AiTL/actions/runs/49099683536); [PR #15](https://github.com/henrywork059/AiTL/pull/15) passed [PR CI 49099326776](https://github.com/henrywork059/AiTL/actions/runs/49099326776), and PR #16 integrated the approved working-logic documentation. The post-merge run passed backend/frontend, seeded-network producer and independent verifier, aggregate checks and CI01/CI03 advisory checks.

This is a release-metadata promotion only. Owner acceptance is explicit authorization, not an independently observed owner Windows/ESP test. Prior Windows software/browser trials remain evidence at their recorded implementation revisions. OT00–OT09 accuracy, reference-PC performance, stress/endurance, native migration, physical qualification, research freeze and all safety gates remain open or unchanged as applicable. Legacy simulator/tracker defaults and opt-in experimental tracking are preserved; no physical-output authority, field-performance claim, or public-road actuation is granted. Exact stable-promotion commit `27e10a838d592672e0a31c16f65db295fcf42cf6` passed [CI 49102695003](https://github.com/henrywork059/AiTL/actions/runs/49102695003).

## Latest validation and policy records

On 14 December 2026 (HKT), the owner-supplied standard Windows runner transcript recorded successful automated checks, frontend build, 22/22 live smoke checks and service startup after targeted manual startup recovery. See [PATCH_0_6_5](PATCH_0_6_5.md#post-consolidation-owner-windows-validation--14-december-2026-hkt). This is owner-reported executed software validation, not independent hardware, manual browser, resource/endurance or field qualification.

The former feature branch was deleted during owner-authorized consolidation and subsequently recreated for documentation work; verify actual remote inventory and authorization before every write. Historical branch commands below are archival. [WL01–WL12](WORKING_LOGIC.md) and [LC01–LC18](LOGIC_CONFLICT_AUDIT.md) are approved/derived design records, not implemented policy or new runtime authorization.

The release `VERSION` notes preserve the original promotion-time statement that exact promotion CI was pending; the subsequent exact promotion CI result above supersedes that dated note. `VERSION` and the frontend version mirror remain unchanged.

See [DEVELOPMENT_TRIAGE](DEVELOPMENT_TRIAGE.md) for the dated documentation-branch CI failure and subsequent successful push.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_5 Stable`. The runner provides fresh software validation; previous local Windows trials are documented in the patch record. Optional tracking requires `MESH_EXPERIMENTAL_TRACKING=1`. Preserve default operation and keep physical outputs disabled.

See [PATCH_0_6_5](PATCH_0_6_5.md) and [ROADMAP](ROADMAP.md). Calibration must be revalidated after camera movement or backend restart. Physical queue length remains unavailable; association/conflict outputs are experimental advisories.

---

## Historical accepted baseline and earlier evidence

# 0_6_4 — Owner-accepted stable release

Stable release `0_6_4`; previous version `0_6_3`; passed baseline `0_6_4`.

The owner explicitly accepted candidate 0_6_4 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `6046a8e7d15b9a17cf78f98181e1cc42fd9efd49` passed [candidate closure CI 46170543624](https://github.com/henrywork059/AiTL/actions/runs/46170543624) and [PR CI 46171206625](https://github.com/henrywork059/AiTL/actions/runs/46171206625). [PR #12](https://github.com/henrywork059/AiTL/pull/12) merged as `a590b4c94a1b0fdea932abef1f97a662da8565a6`; Git tree SHA `449358d9c6e1564fd8d82b27ca6a5de21b9ee2f9` is identical to the accepted candidate tree.

This promotion changes release metadata only. The bounded Update 28D camera-workspace ownership, functional compatibility and rollback scope is software-qualified and owner-accepted. Full Update 28/S04 migration remains open; no engine replacement, production detector equivalence, target Windows resource acceptance, physical qualification or field-performance claim is implied. Legacy default, saved data, negative evidence, six reserved holdouts, research freeze, mandatory migration and all physical-output/safety restrictions remain unchanged. Numbered roadmap remains 29/39 delivered. Exact stable-promotion CI is separate and must be verified on its own SHA.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected release label: `0_6_4 Stable`. With the optional native runtime enabled, verify Camera Sources A/B/C/D switching preserves the isolated generation, tick and draft settings; pause/resume, advance, capture, exit and return to the legacy camera without modifying saved settings. Keep physical outputs disabled. Owner acceptance does not independently establish Windows/ESP physical qualification.

See [PATCH_0_6_4](PATCH_0_6_4.md).

---

# Historical 0_6_4 candidate qualification — before stable promotion

Candidate `0_6_4`; previous version and passed baseline `0_6_3`; owner PASS pending. Feature branch only. Exact implementation HEAD `ffba4c56aa70ad0b747fcb1335206dc7cb9eed03`: [standard CI 46169431177](https://github.com/henrywork059/AiTL/actions/runs/46169431177), [native SUMO CI 46169431179](https://github.com/henrywork059/AiTL/actions/runs/46169431179), and [Windows browser CI 46169431214](https://github.com/henrywork059/AiTL/actions/runs/46169431214) all passed.

Preserve camera-workspace ownership, generation, current tick and draft settings across A/B/C/D view changes. Existing playback and region-draft retirement, explicit exit release, lease expiry, stale-frame rejection and legacy isolation remain intact. Clarify normalized stationary-approach versus historical legacy waiting metrics without changing calculations or schemas. Four-view ownership/pause/resume/advance/capture identity and backend rollback regressions passed. Browser tests use synthetic API fixtures; actual native HTTP and renderer trials remain separate evidence.

The bounded Update 28D functional software scope is qualified at the implementation SHA; full Update 28/S04 migration remains open (29/39 numbered roadmap updates delivered). Candidate metadata closure CI and owner Windows acceptance remain pending. Legacy default, saved data, negative evidence, six reserved holdouts, detector research freeze, mandatory migration gates and physical-output restrictions unchanged. No production equivalence or physical safety qualification. No other objective started.

See [PATCH_0_6_4](PATCH_0_6_4.md) for complete evidence, limitations and owner test.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_4 Candidate`. In Camera Sources, open Native evaluation camera with the opt-in native runtime enabled, start a session, advance, switch A/B/C/D, verify identical generation/tick and draft settings; pause/resume and advance; inspect capture identity; exit and verify release and unchanged legacy camera/region settings. Check native failure/lease expiry and explicit rollback; never enable physical outputs. Compare normalized and historical metric labels without treating them as equivalent. Owner PASS and exact closure CI are required before promotion.

---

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

See [PATCH_0_6_3](PATCH_0_6_3.md).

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

---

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

See [PATCH_0_6_2](PATCH_0_6_2.md).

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

---

# 0_6_1 — Owner-accepted stable release

Stable release `0_6_1`; previous version `0_6_0`; passed baseline `0_6_1`.

On 28 November 2026 the owner explicitly accepted candidate 0_6_1 as PASS and authorized stable promotion after merge and CI qualification. Exact accepted HEAD `fd01cedf733b1f6920d4548405b2490aea16bb8c` passed [candidate CI 46157886256](https://github.com/henrywork059/AiTL/actions/runs/46157886256) and [PR CI 46159292927](https://github.com/henrywork059/AiTL/actions/runs/46159292927). [PR #9](https://github.com/henrywork059/AiTL/pull/9) merged as `dd3aa64f707b4bbcb3de38b5a05706aa24decbbd`; Git tree SHA `63306f9f0a56b531be89652b008e23086be5f99b` is identical to the accepted candidate tree.

This promotion changes release metadata only. Update 30 dashboard/device software and Update 32 independent isolated simulation software are qualified; their implementation CI, retained responsive screenshots and negative evidence are recorded below. Full replacement-dependent Update 32 and S04 migration remain gated. Legacy simulator default, existing saved data, six reserved holdout captures, safety interlocks, physical-output prohibitions and deferred research remain unchanged. No other update is started or declared complete. Numbered roadmap remains 29/39 delivered, with 10 open rows including two hardware-blocked rows. Owner PASS is explicit acceptance of this candidate, not independently witnessed owner Windows/ESP hardware testing or a certification of public-road readiness. Exact stable-promotion CI is separate and must be verified on its own SHA.

## Run the accepted baseline

```powershell
git switch main
git pull --ff-only origin main
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected release label: `0_6_1 Stable`. Verify legacy default, saved camera profiles and regions, and separate authorized physical tests if applicable. This is the owner-side validation command, not an independently executed hardware test.

See [PATCH_0_6_1](PATCH_0_6_1.md).

---

# Historical 0_6_1 candidate qualification — before stable promotion

Candidate `0_6_1`; previous version `0_6_0`; passed baseline `0_6_0`. Owner PASS pending. Feature branch only; main remains accepted stable 0_6_0. Update 30 software scope is closed at the qualified implementation HEAD `9f605a7a1e775d5649a0954ea05216f40a7f4b83`; physical Windows/two-ESP acceptance remains separate. This candidate retains concurrent post-baseline development and negative evidence already on that branch; it does not qualify other roadmap objectives by association.

Exact implementation standard CI [46155774666](https://github.com/henrywork059/AiTL/actions/runs/46155774666) and Windows browser CI [46155774623](https://github.com/henrywork059/AiTL/actions/runs/46155774623) passed all steps. Prior standard CI [46155509088](https://github.com/henrywork059/AiTL/actions/runs/46155509088) and Windows CI [46155509179](https://github.com/henrywork059/AiTL/actions/runs/46155509179) passed on 6abde9c08ef6e10b17d9d064c7c5c203f72926b7. Independently downloaded [browser archive 15268100013](https://github.com/henrywork059/AiTL/actions/runs/46155774623/artifacts/15268100013): SHA-256 5a91f911d524bd115ec96833ee319c8fb6b28156a868bd28a7116cc514902dff matched; all 16 ZIP members passed CRC. Independently inspected actual dashboard/cameras 1440×1000 and diagnostics 600×900 screenshots. Camera A with original IP retained, simulation pair saved, no false live preview after failed start, explicit error visible; dashboard independently shows 2 saved ESPs, 1 connected and 1 fresh physical-frame fixture, with unavailable pipeline/validation separate; wrong diagnostic identity rejected. Actual browser assertions, TypeScript/build, 15 source/frame admission cases, offline backend regressions, seeded network evidence verification and dependency audits passed. Synthetic HTTP fixtures and fake device sessions, not actual physical measurements.

Software changes since prior stable include the Update 30 device/dashboard work: strict status and mode acknowledgments, separate stale/unavailable states, selected camera frame admission, fresh identity checks, diagnostic selection and report ownership, dashboard device health, save/connect/start/stop/disconnect confirmations, confirmed profile removal, and mirrored simulation pair creation and failed-start recovery. Existing APIs, saved registry schema, legacy default, protected transition interlocks and physical-output prohibitions unchanged. The browser transition fixture exercises the real Camera Settings component and strict API helper, not the complete production App/hardware path. Diagnostic preflight is not an atomic cross-client lease. A historical mode error remains visible in the final browser fixture after source recovery; it is not a fresh failure or proof of hardware behavior. Local checkout unavailable (DNS); CI executed the actual test suites. Physical calibration, replacement default migration (S04), trained detector absolute qualification, six reserved holdouts and resource/owner gates remain unchanged; no new research or actuation.

## Owner verification

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_1 Candidate`. Verify existing saved profiles/regions, independent camera selection, stale/unavailable preview, connection retry and disconnect preserving saved settings; test two actual ESPs and simulation enter/exit on the authorized owner Windows PC separately. No physical signal output. Do not infer owner PASS from CI. Exact candidate metadata commit CI must be checked separately; implementation CI is not its result.

See [PATCH_0_6_1](PATCH_0_6_1.md).


## Update 32 — independent software scope closure (same candidate 0_6_1)

Update 32 independent isolated simulation workspace software scope is qualified and closed at exact implementation HEAD `d0063192ed5c9ee8ffa5263c778dd5909f416522`. Standard CI [46156955212](https://github.com/henrywork059/AiTL/actions/runs/46156955212) and Windows browser CI [46156955313](https://github.com/henrywork059/AiTL/actions/runs/46156955313) passed every step. Previous standard CI 46156668693 and earlier 0_6_1 release CI 46156161796 passed. Retain the failed browser run 46156668689: test selected already-active B rather than changing source; corrected B-to-C assertion passed, without weakening the production guard. Browser archive [15268146900](https://github.com/henrywork059/AiTL/actions/runs/46156955313/artifacts/15268146900) independently downloaded; SHA-256 cd5d8f1982bc4020810566231496244d6ade978a4bf005751f3a0b789f04eb7b matched, all 18 ZIP members CRC clean. Actual 1440x1000 desktop and 600x900 narrow screenshots independently inspected: view D, unobstructed synthetic canvas, wrapped controls, applied native/compact/busy/adaptive seed 99, paused at 5.0 s, requested pedestrian walk versus applied no new entry, separate evaluation coordinate plane. Timeline header visible on narrow screen; rows lie below the captured viewport, verified by actual browser assertions rather than visual inspection alone. Standard offline/seeded evidence suite, dependency audit, TypeScript/build, real-clock desktop/narrow cases, four transforms, reset, view-switch playback retirement, draft editor retirement, failure/recovery and WebGL fallback all passed. Executed software with synthetic API fixtures, not actual SUMO motion/performance or physical tests. No new engine/default, firmware, saved-data format or physical authority. Replacement-dependent full Update 32 acceptance remains gated by S04; retain IN PROGRESS row with independent software scope closed. Numbered table remains 29/39 delivered; no other update started. Candidate 0_6_1, baseline 0_6_0 and owner PASS pending unchanged.

---

# 0_6_0 — Owner-accepted stable release

Stable release `0_6_0`; previous `0_5_78`; accepted baseline `0_6_0`.

On 28 November 2026 the owner explicitly accepted candidate `0_5_78` as PASS and authorized promotion to stable `0_6_0` after CI and merge qualification. Exact candidate HEAD `ff76e1a465b031990e5184626f4a08f762cfd0ff` passed [release CI 46042804089](https://github.com/henrywork059/AiTL/actions/runs/46042804089) and [PR CI 46042810610](https://github.com/henrywork059/AiTL/actions/runs/46042810610). [PR #8](https://github.com/henrywork059/AiTL/pull/8) merged as `9b93a9e653e9e4b5d3b0d96b5c2bb5a3db288a59`; comparison confirmed no file differences between the candidate and the merge tree. Earlier implementation [native CI 46041638617](https://github.com/henrywork059/AiTL/actions/runs/46041638617) and standard CI 46041638586 passed. See [PATCH_0_5_78](PATCH_0_5_78.md) for the coordinate qualification and limitations.

This is an owner-authorized release metadata promotion only: no application logic, firmware, saved configuration, simulation default or physical output authority changes. Owner PASS is explicit acceptance, not an independently witnessed Windows or hardware test. Stable means the accepted student-prototype baseline, not certified public-road readiness. S04 migration remains incomplete: physical camera calibration, production coordinate/wait equivalence, trusted detector validation and resource qualification remain separate outstanding gates. Original roadmap remains 30/39 delivered; no additional development objective started. Promotion CI on the exact stable commit must be checked separately; do not infer a new CI result from the preceding candidate.

## Run the accepted baseline

From the repository root:

```powershell
git switch main
git pull --ff-only origin main
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected release label: `0_6_0 Stable`. Verify legacy simulator default and existing saved regions. This command is an owner-side check, not a claimed execution in this promotion. Development branch remains `feature/interactive-3d-simulation`.

See [PATCH_0_6_0](PATCH_0_6_0.md).

---

# V0578 — Qualified simulator editor-edge coordinate compatibility (Update 28B)

Candidate `0_5_78`; previous `0_5_77`; accepted baseline `0_5_0`. Update 28B only. The software semantic coordinate and saved-region compatibility objective is qualified; no production camera calibration or full S04 migration acceptance. Original roadmap count remains 30/39 delivered, not owner acceptance.

Exact 0_5_77 release CI 46040786995 passed. Exact implementation HEAD `9950196253efabb69e6b85a28d1e60f90ec62669`: [standard CI 46041638586](https://github.com/henrywork059/AiTL/actions/runs/46041638586) and [native CI 46041638617](https://github.com/henrywork059/AiTL/actions/runs/46041638617) passed. [Fresh native artifact 15221111551](https://github.com/henrywork059/AiTL/actions/runs/46041638617/artifacts/15221111551) independently downloaded and SHA-256 matched `b0a8a8220924ecd01d44e9ecc35d6c905fba21db3ee1fca22ea3e6e6a0d2cdf5`. Independent NumPy interpolation, per-view polygon ray crossings and decoded image comparisons verified 11 capture archives (9 standard midblock, 1 compact, 1 wide), 44 exact decoded mirrored views, 556 truth assignments and class/kind counts, 154 truth-region and 154 palette-region outlines, 11 disposable saved-crosswalk fixture SHA-256 digests and the retained unchanged-after-preview records. All 556 truth anchors were inside the tested semantic domain; first matching assignments crossing 34, slanted 290, full-frame fallback 232. The palette outline check is not a trained detector or an independent palette detection accuracy evaluation. Actual integrated native CI exercised temporary save/reload, side-specific A/B geometry, legacy side filter, inclusive full-frame bounds, original polygon preservation and read-only preview. The independently checked retained fixture bytes support integrity; the temporal unchanged-after-preview assertion is from the executed CI trial. Actual executed synthetic evidence, not field data.

Root cause: legacy editor uses continuous image-edge coordinates with inclusive 0..1280 / 0..720 bounds; older ordered-region preview used raster pixel-centre bounds and mirror arithmetic. Corrected edge mirror uses width-x/height-y; native centre landmarks convert by +0.5 to edge coordinates; declared semantic crossing/road knots remain. Additive mapping contract `semantic_midblock_image_edges_v2` and landmarks disclose transform version while preserving existing assignment identifier and request shape. Slanted edges split at band boundaries; per-view bottom-centre is inverse mapped into the original ordered polygon, strict first match, explicit null outside domain. Native pixel-centre profile and historical rectangle-preview contract unchanged; saved production data, production counting/control, camera inference and firmware unchanged. Calibration limitations: no verified homography, perspective/lens distortion, mounting angle, physical landmark correspondence or real-camera calibration; vertically flipped box bottom centres and strict boundary memberships need not be invariant. No production coordinate parity or trusted trained-detector claim. Legacy simulator remains default, physical actuation prohibited, owner PASS pending. Prior PR #8 CI 46042448011 and exact 0_5_78 release/PR CI are merge gates, not presumed passed.

## Owner validation

From repository root:

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Verify footer `0_5_78 Candidate`, legacy default and unchanged saved regions. Check both camera-side polygons and reload; isolated preview must not modify saved data or grant detector/control authority. Focused test: `python AI_Traffic_Light/scripts/test_native_compatibility.py`. Audit retained ZIP: `python AI_Traffic_Light/scripts/verify_s04_evidence.py <archive-path> --sha256 b0a8a8220924ecd01d44e9ecc35d6c905fba21db3ee1fca22ea3e6e6a0d2cdf5 --tamper-check`. Physical calibration and owner Windows acceptance remain separate.

See [PATCH_0_5_78](PATCH_0_5_78.md).

---

# V0577 — Independently qualified simulator waiting-time measurement (Update 28A)

Candidate `0_5_77`; previous `0_5_76`; accepted baseline `0_5_0`. Update 28A only: software measurement and explicit comparison verdict qualified, not production wait equivalence or full S04 closure. All 39 original roadmap milestones retain their prior status; 30/39 delivered. Owner PASS remains pending.

Exact application HEAD `f88994700d08e2b54222dbd6d94e6c71f0546658`: [standard CI 46039170194](https://github.com/henrywork059/AiTL/actions/runs/46039170194) and [native CI 46039170178](https://github.com/henrywork059/AiTL/actions/runs/46039170178) passed every step. [Actual native evidence archive 15218724611](https://github.com/henrywork059/AiTL/actions/runs/46039170178/artifacts/15218724611) independently downloaded and SHA-256 matched `760ebf4d0a51238d3cac6d5d287293937b319614103cce04d4786d0a9432e85b`. Exact verifier Git blob `6d204dcdba410ce32b4da30326b8dc0dfb05eed0` executed locally; a second independent per-agent consecutive-interval implementation grouped episodes and reconciled all 8 x 2500 frames (20,000 timeline samples), 99,642 agent observations and 222 completed/censored episodes, every queue sample, episode duration, peak and integral, raw timeline digest and within-engine trace-repeat hash. Seed 42, 500 s, 0.2 s sampling, two repeats per arm. Actual executed synthetic simulations, not field data.

| Trial | Left vehicle / pedestrian wait (agent-s) | SUMO vehicle / pedestrian wait (agent-s) | SUMO minus left (agent-s) |
| --- | --- | --- | --- |
| Legacy motion vs SUMO (unmatched demand and geometry) | 1112.2 / 1761.0 | 129.4 / 15.4 | -982.8 / -1745.6 |
| Finite reference vs SUMO (matched offered demand and service gates) | 144.0 / 57.2 | 129.4 / 15.4 | -14.6 / -41.8 |

Finite arms both observed 8 vehicle passages and 14 pedestrian crossings. The finite reference is not production legacy; motion/path dynamics differ. The normalized stationary-approach wait contract counts consecutive 0.2 s observations within [-1,0) on the same gate/span with normalized displacement speed at most 0.01 gate lengths/s, excluding discontinuous visits and separating censored episodes. This is not the historical blocked-motion or desired-speed-deficit metric. Measurement replay and within-engine repeatability PASS; exact totals unequal; production historical wait parity NOT ESTABLISHED. No superiority claim or arbitrary equivalence margin. No runtime/controller/API/firmware changes, saved-data migration or simulator default switch. S04 remains gated on production compatibility and other outstanding requirements. No public-road authority. Exact release-bundle CI and owner Windows acceptance remain separate.

## Owner validation

From repository root:

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Verify footer `0_5_77 Candidate`, normal legacy simulator and unchanged saved profiles. Focused offline test: `python AI_Traffic_Light/scripts/test_simulation_gate_metrics.py`. To audit the downloaded CI ZIP from the repository root: `python AI_Traffic_Light/scripts/verify_s04_evidence.py <archive-path> --tamper-check` (see CLI help for optional SHA-256). Retain the documented digest and do not treat synthetic results as owner or physical acceptance. No unrelated development is authorized by this release.

See [PATCH_0_5_77](PATCH_0_5_77.md).

---

# V0576 — Capture freshness, managed dataset integrity and independent S04 evidence candidate

Candidate `0_5_76`; previous `0_5_75`; accepted baseline `0_5_0`. Reconciled authorized HEAD 00f4d542c20899816758114b012e83650a8e9263 retained, including 8 MiB bounded upload regression and historical main integration. Concurrent P3/P4/P5 independent candidate; Updates 30/33/37/38 remain partial, S04 / Update 28 gated. Delivered milestones remain 30/39 (76.9%), not acceptance.

P3: backend snapshot admission rejects upload age outside 0–5000 ms with existing CAMERA_NOT_CONNECTED/HTTP 409; camera status uses the same receiver freshness limit; paused simulation remains capturable. Latest snapshot selection is not an exact preview-frame lock. P4: new persisted capture records add optional content_sha256. Managed YOLO builder excludes recognized isolated-evaluation origins, engines and native coordinate space even without the historical explicit flag; verifies label identity/dimensions; records SHA-256 of generated YAML/images/labels. Legacy managed manifests without integrity hashes become rebuild-required without rewriting captures. Training start resolves dataset path, detects newly marked managed YAML even if the manifest was removed, and verifies source image bytes, capture digest when present, normalized labels, YAML/classes, disjoint complete split membership and exact tracked split files before the optional trainer. Build and launch share the existing managed lock. Status returns optional dataset_integrity_sha256, displayed compactly with full value in the UI. Older explicit unmanaged YAML remains supported; deleted marker/manifest from older unmarked builds cannot always be distinguished from unmanaged configuration. Verification is at admission, not continuous authentication; existing historical un-hashed captures are not retroactively authenticated, and trainer-generated cache files are outside the audited input split folders. No real YOLO training, physical actuation or default simulator migration.

Application CI 46030780891 passed on 6bf86a149f330ead6a7920e2449bfaad2a7d8dc3 (126 offline scripts, independent evidence verification, frontend regression/typecheck/build and blocking audit). Existing bounded upload test passed. Initial P3/P4/P5 push/PR CI 46030002243/46030011877 passed; intermediate CI 46030592921 passed. Managed service regression rejects modified copied images/labels, untracked split files, changed original bytes, path alias bypass and missing marked manifest, then admits verified data with deterministic fake trainer; no weights loaded. Real-clock Windows Edge browser CI 46030781055 passed capture, training, review, junction, region and renderer workflows including verified dataset identity. Artifact 15213763479 SHA-256 49b413d570dbdbef84dc106b06b9acb6d1ecc49f03027a5cbf0f224eb82b55b3; capture and training screenshots inspected; synthetic API responses and pre-version-bump footer 0_5_75. Fresh native CI 46030002341 passed; archive 15213988017 SHA-256 6d9342e98d7c5f58b7532f38fd73af99a6ddc1c11af48c441e6e0a6317850d2a verified independently, 44 new capture content digests matched, actual native detail screenshot inspected. Integrated native audit CI 46030592878 passed completely.

P5: seeded network verifier additionally independently enforces local vehicle/pedestrian flow balances, transfer-pipeline counts, monotone cumulative counts, waiting-episode count reconciliation, signal-phase time sum and local/network wait sum. Rehashed raw-only arrival-count tampering rejected. Exact application CI evidence archive 15213359475 SHA-256 8431162908d5d087df196935491af8fe1cd17def78de4994aca37e70847c2677: 12 matched cases, 48 policy arms, 43 member hashes, 732 timeline samples and 19,725 decisions. Cooperative pedestrian wait increased in 11/12 matched cases; do not suppress negative outcomes. Actual executed synthetic queue model, not field measurements.

S04: standalone stdlib verifier scripts/verify_s04_evidence.py exact locally tested Git blob 06c16b163d90bde25bc9e5736f5272f6275f8247 accepts directory or archive plus independent SHA-256; audits 20,000 normalized samples over eight repeated CSV timelines, corresponding raw summaries/digests, six 400+400 HTTP workloads (raw scene/frame mean and linear p95, process working-set sums and CPU deltas), 11 capture archives and 44 synthetic coordinate views, four mirrored half-open footprint transforms, content/inner/outer hashes and nonauthority flags. Three nonmutating negative controls rejected changed wait, latency and capture digest. Locally verified old archive 15204881978 and fresh 15213988017, plus integrated CI audit. Fresh resource mean frame latency: indexed lean 10.4560 ms, RGB lean 17.6045 ms, indexed spawn 11.3491 ms (800 frame reads/configuration); mean final combined working sets 158711808, 173279232, 210978816 bytes. Nonrandomized Windows CI diagnostic workload, not owner budget. Finite native/reference passages each 8 vehicle and 14 pedestrian crossings; waits 129.4 vs 144.0 vehicle-agent-s and 15.4 vs 57.2 pedestrian-agent-s; not equivalent. Palette-only synthetic control canonical vehicle 96/96 matched, pedestrian 40/43 truth and 40/41 predictions, not trained detector performance. No production calibration/common wait estimand, trusted trained holdout, owner Windows/ESP resource/rollback approval; S04 stays gated. Legacy remains default, native isolated evaluation only; no public-road authority.

See [PATCH_0_5_76](PATCH_0_5_76.md) and [LOCAL_TESTING](LOCAL_TESTING.md).

---

# V0575 — Independent source-qualified capture, training-safety and evidence-verification candidate

Candidate 0_5_75; previous 0_5_74; accepted baseline 0_5_0. Independent concurrent P3/P4/P5 progress, partial Updates 30/33/37/38. Updates 31 and 36 remain delivered candidates from 0_5_74. 30/39 delivered candidate milestones (76.9%), not owner acceptance. Update 28 / S04 remains gated.

P3: NativeProjectionView remounts source-specific client workspace when source ID changes; previous native view/playback state retires without changing legacy simulator default. P4: Dataset capture checks latest backend frame against optional expected source ID and upload/simulation mode, rejecting mismatch with HTTP 409 before writing; existing callers remain supported. The capture page requires current non-stale selected feed, sends source/mode identity and verifies returned record; status errors withdraw stale capture readiness. Training and managed-dataset polling now use strict, scoped reads and clear prior ready states on errors; Start training rechecks live availability and managed dataset readiness, with no CI execution of actual YOLO training. Review rejects false ready/split responses. Explicit evaluation-only (detector_input_eligible=false) native captures are excluded from managed YOLO train/validation, with separately reported exclusion count and preserved legacy eligibility semantics. Side A/B region editor now remounts SVG drag vertices on side switch to retire stale native hit geometry. The independent two-camera race regression permits legitimate fail-closed expired cache and still rejects wrong-source publication.

P4 exact real-clock Windows Edge browser CI 46025031969 PASSED on application tree b6c0f1e2ca5584c81fd0758478e4f730cac959ce. It exercised actual pointer input, source-change capture rejection and recovery, decoded synthetic HTTP preview, stale/ready/error training transitions, saved crosswalk regions and side-specific vertex repaint, junction topology and source ownership, review labels/build/delete, render/rollback. Verified artifact 15210369050 SHA-256 6bf6a116c42999f2d226e3f0cdcb0473dbc3aff675920939278778ba964a1fba, with capture, training, crosswalk, junction and review screenshots actually inspected. Synthetic API and HTTP image fixtures only; not a physical ESP or trained detector. Standard CI 46022866121 PASSED full offline, seeded batch, build/audit at prior implementation tree; exact latest CI 46025214608 passed offline regressions including deterministic camera race correction, and was executing the seeded batch during release preparation. Release commit CI and owner Windows PASS remain pending.

P5: Read-only verifier validates 43 manifest member hashes and reconciles every raw fixture's 36 primary policy rows, 96 local fairness rows, 732 timeline ticks across four policy arms (2928 arm-samples), and 19,725 normalized decision records. Verifier rejects modified CSV metrics, timelines or decisions even when their manifest hashes are recomputed; busy 4/4 repeat scenarios reconcile. Independent actual synthetic experiment archive 15209410327 from standard CI 46021591042 SHA-256 bbb9eefe32d796c90b3cee43f21716f2cf714f872690e6f43c8bd2b5fc1a4598 passed archive digest and content reconciliation. 4 seeds x 3 densities x 120 seconds; primary fixed/adaptive/cooperative, pedestrian-aware secondary. Cooperative versus adaptive has higher pedestrian wait in 11/12 cases: light 4/4, normal 3/4, busy 4/4; busy average +32.125 person-s, while vehicle wait average -305.875 vehicle-s. Actual executed synthetic queue model, not field results, proof of physical safety or native/legacy parity. Existing timeline/decision semantic checks cover selected exported fields, not every raw observation.

S04 remains OPEN. Existing native archive 15204881978 and CI 46012562415 qualified 11 synthetic captures/44 mirrored decoded views with a palette control, not a trusted trained detector. Native/reference finite passages each 8 vehicles and 14 pedestrians, but normalized waits remain different: native/reference 129.4/144 vehicle-agent-s and 15.4/57.2 pedestrian-agent-s. Production coordinate calibration or explicit synthetic-only contract, common wait estimand, trained holdout/detector proof, owner-PC Windows/resource budget and rollback acceptance remain missing. Freeze optional geometry polish. Legacy simulator stays default; native trial is opt-in. No public-road actuation, stored-data migration, accepted baseline promotion, main merge, or owner PASS claim.

See [PATCH_0_5_75](PATCH_0_5_75.md) and [LOCAL_TESTING](LOCAL_TESTING.md).

---

# V0574 — Independent network, region, AI review and reproducible experiment candidate

Candidate `0_5_74`; previous `0_5_73`; accepted baseline `0_5_0`. Updates 31 / U02 and 36 / E02 delivered as software candidate milestones. Updates 30, 33, 37 and 38 partial; Update 28 / S04 remains gated. Owner PASS pending.

Crosswalk editor confirms frame availability, withdraws stale preview, locks mutations during save, preserves failed drafts and maps real pointer input through inverse SVG coordinates with side/pointer ownership. Camera-side assignment and independent region polygons persist. Network protects drafts during failed polls, withdraws stale observations, and qualifies camera reassignment/cancel plus topology link creation/edit/delete/recreation. Dataset Review gates save on matching decoded image and label revision, rejects corrupt/wrong-size images and mismatched save/delete identities, supports actual positive/negative annotation edits, cancellation/deletion, managed build and stale rebuild eligibility. Real-clock CDP trials exercise pointer gestures and capture identity. No backend route, data schema, dependency, signal authority or simulator-default changes.

Application and test qualification: exact [standard CI 46018941752](https://github.com/henrywork059/AiTL/actions/runs/46018941752) on `9e006c900814f65e3e82c76db98fefb815144560` passed compilation, structure, full offline suite, seeded batch, frontend data-access tests, typecheck, build and blocking audit (zero vulnerabilities reported). [Browser CI 46016827486](https://github.com/henrywork059/AiTL/actions/runs/46016827486) on `f18cd41995fd30ef8be305d1d038bca37cc95942` passed all workspace and renderer tests. Later application-qualification commits changed only the two legacy static regression scripts, preserving side-selection and region invariants while checking the new handler. Browser artifact [15205454907](https://github.com/henrywork059/AiTL/actions/runs/46016827486/artifacts/15205454907) SHA-256 `1f672c0f1a6df01ff17b923d3328f60fee6d0960a0ceb9f6b8199071b4f17328` matched; actual region, junction and review screenshots inspected. Tests use synthetic API fixtures, not ESP hardware or trained-model inference. Exact release-bundle standard CI remains pending at publication.

Isolated 120 s queue-model comparisons: 4 seeds (42, 43, 73, 101), 3 demand levels, 12 matched cases, 36 primary policy rows, 96 intersection fairness rows, 4 busy repeats. [Exact standard artifact 15207277149](https://github.com/henrywork059/AiTL/actions/runs/46018941752/artifacts/15207277149) SHA-256 `421b2abbc180b1ded17904f72e61727b00624b1842cb5b36086c4c19292e0c93` independently matched, all 43 member hashes, 216 primary values and 1056 intersection values reconciled; repeated network/local metrics and scenario identity verified. Cooperative minus adaptive pedestrian wait increases in 4/4 light, 3/4 normal and 4/4 busy cases; busy mean +32.125 person-s, vehicle wait mean -305.875 vehicle-s. Secondary pedestrian-aware policy retains adverse cases and vehicle-wait tradeoffs. No tuning, statistical generalization or field claim. Add a standalone read-only evidence verifier (stdlib, no simulator imports) whose exact staged Git blob was matched to locally tested source. It passed two retained full CI archives, and rejected wrong external digest, altered CSV with original or recomputed member hash, and rehashed altered busy repeat. Integrate full batch verification into standard CI and focused smoke/tamper regression; these new CI integrations await exact release CI. Timeline/decision exports are hash-checked, not semantically replayed by this verifier.

Native qualification remains separate: [native CI 46012562415](https://github.com/henrywork059/AiTL/actions/runs/46012562415) and 46011851179 passed; 11 synthetic capture archives/44 images, palette control only, no trusted model holdout. Independently reconciled native/reference normalized timeline metrics and matched resource workloads remain documented in [SIMULATOR_MIGRATION_GATES.md](SIMULATOR_MIGRATION_GATES.md). Finite passage counts match 8 vehicles/14 pedestrians, but native/reference normalized waiting differs (129.4/144.0 vehicle-agent-s; 15.4/57.2 pedestrian-agent-s). Production coordinate calibration/common estimand, trusted detector validation, owner resource budget/Windows and rollback acceptance remain open. Legacy simulator remains default; no public-road signal actuation, no baseline promotion. Partial 30 owner live device/mode acceptance; partial 33 capture/training workflow; partial 37 trusted holdout; partial 38 endurance/master evidence. Updates 32/34 retain dependency gates.

See [PATCH_0_5_74](PATCH_0_5_74.md) and [LOCAL_TESTING](LOCAL_TESTING.md).

---

# V0573 — Independent P4 hardware-first workspace candidate

Candidate `0_5_73`; previous `0_5_72`; accepted baseline `0_5_0`. Update 29 / U01 delivered as candidate; Updates 30–31 / U02 and 33 / U02 partial. Owner PASS pending.

Six navigation groups (Overview, Devices, Network, Simulation, AI Lab, Analytics); all 16 nonlegacy destinations preserved, simulation workspace opt-in. Shared desktop/mobile shell with API/source-mode/version context, skip link and responsive picker. Camera workflow retains transport/profile handlers; device form and diagnostics layout simplified, empty-state media text corrected. Dashboard distinguishes unavailable validation and source status. Crossing inspector selection reveals the selected node, existing keyboard/pointer connections and persisted coordinates retained. Model registry uses strict reads, searchable active/default-prioritized model list, refresh/error handling and responsive upload/settings. Existing backend routes, data formats, model files, camera transport, protected signal decisions and physical restrictions retained. No new dependencies or production backend changes in the independent P4 batch.

Application revision `58b88d4f119347fa8abfaabc592dff10dfaae781`: [standard CI 46008844336](https://github.com/henrywork059/AiTL/actions/runs/46008844336) passed all steps, including 126 discovered offline regression scripts, frontend data-access tests, typecheck, build and blocking npm audit. [Browser CI 46008844185](https://github.com/henrywork059/AiTL/actions/runs/46008844185) passed workspace, renderer and integration trials. Actual headless Windows browser renders of production components with synthetic API fixtures; not field evidence. [Artifact 15203510241](https://github.com/henrywork059/AiTL/actions/runs/46008844185/artifacts/15203510241) SHA-256 `3f88d3f71ef4c2c169eab84d2c2c34226e7e9727440ebe94a742f123b91fac41` independently matched. Corrected camera screenshot inspected: high-contrast empty preview, selected camera B connected but no received frame, stopped stream and camera A unchanged. Corrected network screenshot inspected: one saved link, selected crossing visible, inspector endpoints North [2] / South [4], no verified signal, no assigned cameras. Browser assertions cover camera selection, failed probe/profile retention, retry/start/stop, unverified-frame rejection, other-camera isolation, keyboard link creation/save/visible retention/API reload, model filtering/load/error/recovery, missing validation and responsive navigation/overflow. Exact release commit standard CI pending at publication. Prior native CI 45996915921 passed separately; not an S04 migration acceptance.

Update 29 / U01 delivered as a software candidate (navigation inventory, narrow/desktop browser and existing route/keyboard controls); 28/39 numbered milestones delivered as candidates (71.8%), not owner accepted. Updates 30, 31 and 33 remain partial: owner live Windows camera/editor and simulation-mode checks; comprehensive topology edit/delete, source assignment and stale observation workflow; capture/review/edit/export and training workflow acceptance, respectively. Network fixture proves UI/request/reload behavior; offline backend tests separately prove persistence and invalid-link rejection. Browser model activation uses mock API responses, not actual YOLO inference. Existing scrollable map can clip other nodes while selected node remains visible. Preserve existing light/dark tokens; no further optional restyling. S04/Update 28 remains open: legacy-compatible metrics, production coordinate calibration, trusted detector evidence, owner-PC matched resource/latency budget and acceptance, rollback and migration gates in [SIMULATOR_MIGRATION_GATES.md](SIMULATOR_MIGRATION_GATES.md). Updates 32/34 remain gated. No public-road signal actuation or accepted baseline change.

See [Patch 0_5_73](PATCH_0_5_73.md) and [local testing](LOCAL_TESTING.md).

---

# V0572 — Isolated SUMO two-junction corridor and spillback

Candidate `0_5_72`; previous `0_5_71`; accepted baseline `0_5_0`; Update 27 / S04. Owner PASS pending.

The optional `CorridorSession(seed)` generates a trusted two-junction SUMO fixture with centres 45 m apart and directed vehicle route WA → AB → BE. It reuses the pinned native child process, lane-leader exit-space admission and validated per-junction phase mapping. SUMO owns continuous vehicle motion and persistent IDs. `set_junction_phases` requires explicit virtual phases for both A and B; independently validated permissions, internal vehicle occupancy and pedestrian crossing occupancy restrict each junction. The downstream exit-space gate prevents upstream admission during observed spillback. No new dependency, saved topology integration, HTTP endpoint, frontend selection, physical output or live signal authority; standard shadow and legacy defaults remain unchanged.

Application revision `807864fafaf14eab75721cebddb542943635c774`: [standard CI 45765997190](https://github.com/henrywork059/AiTL/actions/runs/45765997190) and [native SUMO CI 45765997178](https://github.com/henrywork059/AiTL/actions/runs/45765997178) passed. Native JSON inspected in job logs; [artifact 15091264465](https://github.com/henrywork059/AiTL/actions/runs/45765997178/artifacts/15091264465). Seed 42, two 800 s runs, step 0.2 s (4000 steps/run); identical SHA-256 digest d539ea50feb3d0501a7d638d6d04d82e297bc6e4dd0eca6b2ef41b48695a3d63 and all metrics. Per run all 16 distinct vehicle IDs observed entering and leaving AB then arriving; no duplicate snapshot IDs or active/arrived overlap, all 4 pedestrians arrived. Peak observed AB occupancy 4 vehicles; 324 blocked-admission checks with stopped upstream demand and connector front-bumper position below 12 m, of which 207 occurred during downstream all-red. 75 ticks with simultaneous nonempty grants and different requested phases; 4 authorized pedestrian crossing entries and 13 per-person CLEAR occupancy samples. Link travel time is measured from first sampled AB entry to first sampled internal B entry and includes waiting, not door-to-door journey time. Per-ID seconds: v0 109.8, v1 134.0, v2 133.6, v3 111.6, v4 29.0, v5 13.2, v6 13.4, v7 13.2, v8 11.8, v9 13.2, v10 13.4, v11 13.2, v12 12.0, v13 13.2, v14 13.2, v15 13.0. Offline corridor admission, prior native trials, lifecycle and mapping checks, standard compile, structure, offline regressions, frontend tests/typecheck/build and blocking audit passed. Executed synthetic simulation, not field evidence. Exact release commit CI pending at publication.

Restricted eastbound route and explicit phase schedules (B initially all-red for 120 s) deliberately generate congestion; no optimized cooperation, arbitrary configured topology, calibrated demand, general network capacity guarantee, collision certification or superiority claim. The observed peak occupancy is not a universal capacity limit. Sampling at 0.2 s cannot establish continuous-time physical safety. Earlier single-junction controlled fixture still reported emergency-braking warnings. Existing benchmark and normal camera simulation/editor remain unchanged; no new browser or owner Windows/ESP acceptance. Default migration (Update 28) requires separate parity, resource and rollback evidence; do not switch prematurely. No public-road actuation. 27/39 candidates delivered (69.2%); next Update 28 / S04.

See [Patch 0_5_72](PATCH_0_5_72.md).

---

# V0571 — Isolated SUMO lane queues and turning scenarios

Candidate `0_5_71`; previous `0_5_70`; accepted baseline `0_5_0`; Update 26 / S04. Owner PASS pending.

The trusted synthetic SUMO scenario is internally opt-in via `GeneratedSession(seed, lane_scenario=True)`; the standard shadow session and legacy authoritative simulator remain unchanged. The isolated libsumo worker uses the existing validated topology and protected phase upper bound. Seeded finite demand includes straight, left/right turns, a temporary downstream blocker and pedestrians. Lane-leader admission grants at most one vehicle link, rejects insufficient exit space, holds vehicle entry while a pedestrian or vehicle occupies the junction, and allows pedestrian entry only during pedestrian green with no vehicle inside. Yellow, flashing and all-red grant no new entry. No new network listener, frontend mode, API schema, dependency or physical output. Native SUMO retains lane following and motion ownership; the admission function is not an independent physical safety controller.

Application/test revision `b850a2a9077a96cbc4cfcd5931d5244eb84ac57b`: [standard CI 45764874498](https://github.com/henrywork059/AiTL/actions/runs/45764874498) and [native SUMO CI 45764874374](https://github.com/henrywork059/AiTL/actions/runs/45764874374) passed. Actual native JSON printed in job logs; evidence artifact [15091029072](https://github.com/henrywork059/AiTL/actions/runs/45764874374/artifacts/15091029072). Two runs, seed 42, each 440 s at 0.2 s steps (2200 steps); identical SHA-256 digest b5f4f58b81dad25f06447517a09062968c1c3fcebfe82d160d5242b6080946f7 and metrics. Per run: 626 stopped-queue ticks (at least two stopped west-approach vehicles), 577 ticks with a stopped vehicle within 8 m of the lane endpoint, 116 blocked-exit checks during vehicle green, 16 observed authorized vehicle entry transitions, 8 authorized pedestrian crossing-edge entry transitions, 21 pedestrian CLEAR continuation occupancy samples (per-person samples, not necessarily distinct ticks), 116 pedestrian crossing-occupancy ticks, both turn exits CN/CS observed, 17/17 vehicle arrivals including the exit blocker and 4/4 person arrivals. Admission, seeded demand, protected permissions, actual entry transitions and prior shadow lifecycle checks passed; standard compile, structure, offline regressions, frontend data-access tests, typecheck, build and blocking npm audit passed. Evidence is executed synthetic simulation, not field data. Exact release commit CI pending at publication.

Single generated junction, restricted route set and conservative single vehicle-link grant are not a calibrated traffic model, collision certification, live controller comparison or throughput improvement. Capacity check uses observed exit rear-bumper space, not a general network reservation/spillback algorithm; occupancy is sampled at 0.2 s. The earlier controlled fixture reported emergency braking warnings; native fidelity, resource and endurance checks remain outstanding. Normal camera simulation and editor are unchanged; no fresh manual Windows drag/save or physical ESP acceptance. Lane scenario is an internal evaluation seam, not a new UI feature. Default engine migration is reserved for Update 28 after parity/resource gates. No public-road actuation. 26/39 candidates delivered (66.7%); next Update 27 / S04.

See [Patch 0_5_71](PATCH_0_5_71.md).

---

# V0570 — Persistent articulated pedestrians and observed gait

Candidate `0_5_70`; previous `0_5_69`; accepted baseline `0_5_0`; Update 25 / S03. Owner PASS pending.

The optional Three.js preview replaces pedestrian box proxies with persistent volumetric figures (head, torso, separate arms, legs, shoes). PedestrianMotion follows canonical observed positions, bounds interpolation to 450 ms, derives gait from observed displacement, stops gait when stationary/paused, and resets on backwards/large jumps, source/density/clock changes or gaps. RoadRenderer retains mesh groups by existing pedestrian slot ID and color; removes absent groups and disposes owned materials. Shared geometry, mirrored heading, curb elevation and existing animation scheduling are retained. No extrapolation, new crossing authorization, simulator speed or controller change. Legacy CSS remains default and retains the source-coordinate editor and overlays. No API, dependency or physical-output changes.

Application revision `40fcd2ea232ae4a79d16ca17d1b7a16e15cf510c`: [standard CI 45755422048](https://github.com/henrywork059/AiTL/actions/runs/45755422048) and [renderer CI 45755422084](https://github.com/henrywork059/AiTL/actions/runs/45755422084) passed. Standard CI executed three Python lifecycle tests on the actual existing movement helper with fixed phase inputs: both directions, WALK entry, CLEAR continuation, non-WALK curb holds, 30 vs 90 reference pixels/s slow/normal fixtures and seeded reentry. TypeScript motion tests passed for stationary/slow displacement, repeated frames, pause/resume, reentry both directions, reset/source/density/gap and removal; sample independence also asserted. Actual WebGL trial directly asserts persistent pedestrian group reference identity, interpolated position, limb rotation, paused gait freeze and removal; drawing, top view, context loss and cleanup passed. React integration confirms opt-in, source change, editor/overlay fallback, retry and rollback. Both blocking audits reported zero known npm vulnerabilities at execution time. Downloaded [artifact 15087790604](https://github.com/henrywork059/AiTL/actions/runs/45755422084/artifacts/15087790604); SHA-256 31048dfc19e162a4076c5031a3c1f74901f73dd67bba2a91ad2572f953358f35 matches metadata; 1000×650 actual screenshot inspected, three figures (two pavements, one crossing), four vehicles, markings and signals visible, MESH_RENDERER_PASS. Screenshot is a deliberately staged rendering fixture, not proof of safe concurrent movements. Package/lock blobs match b72a6215cf357fb94a83f23a8f4af82c6366a75d and faabff6777280a9ab2f52ff47d2e5f9a3bf5d34b. Evidence: executed synthetic tests, not field data.

Backend pedestrian IDs are recycled slots, not persistent trip identities; reentry snaps rather than traverses the scene. Gait is an illustrative distance-derived animation, not a biomechanical model or accessibility classification. Slow fixture tests do not establish full clearance safety. Non-WALK holds test signal-blocked entry only, not physical obstructions/collision avoidance or downstream capacity. The legacy movement helper is unchanged; renderer may trail observations or snap on reset/pause and is not a safety authority. Small low-poly figures, viewport footprint and Vite large-chunk warning remain. Full Windows owner visual/coordinate drag-save acceptance, native GPU performance, endurance and hardware checks pending. No public-road actuation. Exact release commit CI pending at publication. 25/39 candidates delivered (64.1%); next Update 26 / S04.

See [Patch 0_5_70](PATCH_0_5_70.md) and [local testing](LOCAL_TESTING.md).

---

# V0569 — Persistent vehicle meshes and bounded motion interpolation

Candidate `0_5_69`; previous `0_5_68`; accepted baseline `0_5_0`; Update 24 / S03. Owner PASS pending.

The opt-in Three.js preview uses distinct procedural car, SUV, van and bus meshes with body/cabin proportions, windows, wheels and lights. RoadRenderer retains mesh groups by backend vehicle slot ID and shape signature; removes absent groups and disposes owned materials. VehicleMotion interpolates authoritative observed centers and shortest-angle headings for at most 450 ms, without extrapolation or simulator-clock mutation. Large jumps, backwards straight movement, changed shape, source/density change, clock rollback or a gap over one simulation second reset the affected motion; pause/resume snaps to the authoritative pose. RequestAnimationFrame runs only during active interpolation. The legacy CSS renderer remains default and preserves editing/overlay fallback, camera coordinates and all backend APIs and signal authority. No dependency or physical output changes.

Application revision `8abcac5e874f488604bf084983fbe6976f8159d0`: [standard CI 45753991244](https://github.com/henrywork059/AiTL/actions/runs/45753991244) and [renderer CI 45753991208](https://github.com/henrywork059/AiTL/actions/runs/45753991208) passed. Actual deterministic motion regression covers midpoint/end, interrupted interpolation, duplicate snapshot, synthetic turning and mirrors, east/west reentry, pause/resume, reset, density/source change, removal and frame-sampling independence. Browser trial checks four mesh variants, increasing heights, bus detail and shape signature; actual WebGL drawing, pixel variation, top view, context-loss, repeated disposal, and production React editor/overlay fallback, source switch, retry/rollback and cleanup passed. Persistent group reuse/removal verified by source inspection; the browser test does not directly assert group reference identity across updates. Both blocking npm audits reported zero known vulnerabilities at execution time. Downloaded [artifact 15086527983](https://github.com/henrywork059/AiTL/actions/runs/45753991208/artifacts/15086527983); archive SHA-256 f9211ce575f67c11158eb610d188ee899076c7319293fe0aa3b59a802983e110 matched metadata. Actual 1000×650 screenshot visually inspected: four distinguishable orange vehicles, crossing, markings and signals, MESH_RENDERER_PASS. Package and lock blob hashes match prior validated manifests b72a6215cf357fb94a83f23a8f4af82c6366a75d and faabff6777280a9ab2f52ff47d2e5f9a3bf5d34b. Evidence class: executed synthetic fixtures and browser trials; not field data.

Existing backend IDs are recycled slots, not unique trip IDs; large-jump and direction-based respawn detection is heuristic. Straight-road backend does not execute turning paths; turning tests are synthetic. Interpolation intentionally trails observations, may snap on pause/reset or stale gap, and does not measure controller timing or safety. Direct live mesh-object identity assertion, real Windows owner drag/save round trip, native GPU benchmarks, endurance, full-motion visual acceptance and hardware checks remain outstanding. Models are low-poly; viewport footprint and Vite large-chunk warning remain. Pedestrians remain coarse until Update 25. No public-road actuation. Exact release commit CI pending at publication. 24/39 candidates delivered (61.5%); next Update 25 / S03.

See [Patch 0_5_69](PATCH_0_5_69.md) and [local testing](LOCAL_TESTING.md).

---

# V0568 — Opt-in Three.js road renderer

Candidate `0_5_68`; previous `0_5_67`; accepted baseline `0_5_0`; Update 23 / S03. Owner PASS pending.

Three.js 0.187.0 (MIT, exact pin) renders canonical 1280×720 synthetic road geometry, crossing, markings, pavements/kerbs, virtual signals and coarse agent proxies. SimulationCamera3D retains polling, camera controls and source matching; ThreeRoadView owns WebGL lifecycle and RoadRenderer is shared with the trial. Default CSS rendering is retained; select Three.js preview explicitly for compatible snapshots without visible region/detection overlays. Editor/overlay modes, incompatible or absent snapshots and WebGL failures fall back to legacy. Retry or select Legacy view. No API, coordinate, simulator/controller authority or physical output changes.

Application revision `6380561a6038d0dc3ee85a4bd7cf2bd1a0dc705f`: [standard CI 45740124107](https://github.com/henrywork059/AiTL/actions/runs/45740124107) and [renderer CI 45740124021](https://github.com/henrywork059/AiTL/actions/runs/45740124021) passed. Geometry fixtures cover four mirrored views; isolated WebGL draw/pixel/top-view/context-loss/disposal and React integration tests passed (actual component with mocked read-only synthetic scene: default legacy, opt-in, source A→B, top view, editor/region-overlay fallback, loss/retry, rollback and cleanup). Both audits reported zero known npm vulnerabilities at execution time. Exact generated manifest and lock blobs b72a6215cf357fb94a83f23a8f4af82c6366a75d and faabff6777280a9ab2f52ff47d2e5f9a3bf5d34b; eight new lock entries, existing non-root entries unchanged. Earlier 23c screenshot inspected; [23d artifact 15080298917](https://github.com/henrywork059/AiTL/actions/runs/45740124021/artifacts/15080298917) retains screenshot/manifests; no fresh manual inspection claimed. Evidence: executed synthetic browser tests, not field data.

Coarse agents, snapshot stepping, relatively small road footprint, uncalibrated projection and Vite large-chunk warning remain. Detailed vehicle/pedestrian models and interpolation are Updates 24/25. Editor DOM fallback is verified; actual vertex drag/save round trip, full Windows/ESP owner acceptance, native GPU performance, resize stress and matched benchmarks remain pending. No public-road actuation or hardware certification. Exact release commit CI pending at publication. 23/39 candidates delivered (59.0%); next Update 24 / S03.

See [Patch 0_5_68](PATCH_0_5_68.md) and [local testing](LOCAL_TESTING.md).

---

# V0567 — Optional SUMO shadow integration

Candidate `0_5_67`; previous `0_5_66`; accepted baseline `0_5_0`; Update 22 / S02. Owner PASS pending.

The existing CameraFrameService remains authoritative. Optional `MESH_SUMO_SHADOW=1` forwards committed virtual phases to a bounded asynchronous worker and a dedicated libsumo child process through local IPC (no TraCI network listener). Four 50 ms legacy steps produce one 200 ms shadow step; mixed, yellow, flashing or unknown phases grant all-red. Restricted east–west straight vehicle movements and pedestrian crossings are checked against the generated link/conflict matrix, native link mapping and permission readback. Opposing entry is withheld when internal vehicle/crossing edge occupancy is detected. Reset, stop, engine error or backlog overflow invalidate snapshots. Pause stops new legacy ticks, but queued steps may drain. The default is disabled; no automatic dependency install or changes to existing camera/detection/decision/physical outputs. `GET /api/camera/simulation/shadow` is read-only and returns separately labelled synthetic diagnostics; snapshots can lag the authoritative clock.

Evidence class: actually executed synthetic simulation, not field data. Restricted demand, geometry, and illustrative permission cycle differ from the legacy simulator; no matched performance/controller benefit, physical clearance certification, endurance, or owner browser/ESP PASS is established. The native controlled trial and camera integration regression are separate checks, not an end-to-end native PC Studio session. PyPI advisory metadata is time-specific and does not audit bundled native DLLs. Optional packages are pinned to 1.28.0 with wheel hashes; native dependencies are optional and not automatically installed. Keep the existing engine authoritative and opt-in mode restricted to trusted local synthetic evaluation. No public-road actuation, partnership or pilot. Candidate delivery 22/39; next Update 23 / S03 (replacement 3D road renderer).

See [Patch 0_5_67](PATCH_0_5_67.md) and [local testing](LOCAL_TESTING.md). Prior application CI passed; exact release commit CI pending.

---

# V0566 — Frontend dependency security remediation

Candidate `0_5_66`; previous `0_5_65`; accepted baseline `0_5_0`; security prerequisite 21b (not a numbered roadmap completion).

Publish the exact package.json and package-lock.json generated by the read-only Windows dependency trial on parent ccfdc0c86f98e5a76715f16d99f2e083639f802c. Vite 8.2.1 → 8.3.8 (exact direct pin); source-map-js 1.2.1 → 1.2.2 (exact transitive override). Vite's dependency closure also updates Rolldown and its native bindings 1.2.4 → 1.2.19, @oxc-project/types 0.144.0 → 0.156.0, PostCSS 8.5.26 → 8.5.33, nanoid 3.3.18 → 3.3.20, and picomatch 4.0.5 → 4.0.7. Eight optional lock entries added (including WASM/Android bindings, optional @emnapi beta runtime/core, support packages); none removed. Lock entries 68 → 76 including root. Other direct package versions unchanged (React/React DOM 19.2.8, TypeScript 7.0.2, @vitejs/plugin-react 6.0.5). All resolved entries use npm registry HTTPS and SHA-512 integrity. No new app functionality, API, simulator or physical-control changes. Make high-severity npm audit blocking in standard CI; no automatic fixes or force updates.

Audit results are time-specific and do not establish absence of all vulnerabilities. Optional WASM/Android packages (including two pre-release @emnapi packages) are part of the resolver's optional dependency closure, not exercised by the Windows native build. Other platform compatibility, runtime browser/Windows/ESP owner acceptance remain unverified. Remaining direct manifest 'latest' entries retain the existing lock behavior; use npm ci for reproducibility. The security gate for new dependency adoption requires this committed candidate to pass blocking audit, then separate review of the proposed additions. Update 22 remains blocked by pinned SUMO installation, actual smoke scenario and topology validation. No dependency auto-install of SUMO or Three.js, no real-road actuation. Candidate delivery remains 21/39; accepted baseline unchanged.

See [Patch 0_5_66](PATCH_0_5_66.md).

---

# V0565 — Fixed-step legacy simulator adapter

Candidate `0_5_65`; previous `0_5_64`; accepted baseline `0_5_0`; Update 21 / S02.

CameraFrameService delegates timing to a small LegacySimulationAdapter under the existing owner lock. Elapsed monotonic time is represented in integer nanoseconds, accumulated and committed only in 50 ms steps; the old per-refresh fractional step is eliminated. The adapter exposes reset, explicit step, sync, pause, stop and immutable clock snapshot (time, pause, seed). The existing service retains world initialization, seeded RNG, agent movement, render/cache, observation identity and protected signal rules. One existing phase evaluation is shared by both movement types per committed step. Optional constructor-only seed and monotonic clock injection enable reproducible tests without changing HTTP endpoints; production retains the wall-clock-derived default seed. Existing private clock fixture seam is forwarded to the adapter. No new dependencies or physical outputs.

This is a legacy scheduling adapter foundation, not a complete replacement engine. Same seed and elapsed schedule with equivalent phase inputs and no gap over the two-second catch-up bound produce the same committed movement steps; elapsed time above that bound is deliberately discarded, and pause transitions discard uncommitted time since last sync as before (already accumulated substep remainder is retained). Live progression is still demand-driven; it is not an independent background worker, and existing adaptive rule evaluations and evidence expiry still use real time. Scene clock/agents and 2 Hz cached PNG may differ within a render tick; existing API semantics and source IDs are unchanged. Agent lifecycles, renderer, network experiments, and policy are unchanged. The internal clock adapter is only invoked by the camera owner in enabled mode; stop is not an external command interface. No SUMO execution or physical safety claim.

Security gate: previous CI audit JSON (run 45619974507, 25 Nov 2026) identified two high-severity vulnerable packages: locked source-map-js 1.2.1 ([GHSA-68fv-2mgg-jv7q](https://github.com/advisories/GHSA-68fv-2mgg-jv7q), patched range starts at 1.2.2) and direct Vite 8.2.1 ([GHSA-587h-7wmj-h5pm](https://github.com/advisories/GHSA-587h-7wmj-h5pm), audit suggested Vite 8.3.8; additional lower-severity Vite advisories listed in the CI log). The audit step is non-blocking, exited 1, and is not a security PASS. No dependency changes here; package remediation requires regenerated lockfile and fresh audit/build/test evidence. Restrict prototype development server to trusted local access; do not expose it to untrusted networks or open untrusted projects/source maps. Security remediation takes priority before new dependencies; real SUMO smoke and security gates remain blockers for Update 22.

See [Patch 0_5_65](PATCH_0_5_65.md).

---

# V0564 — Simulation engine evaluation foundation

Candidate `0_5_64`; previous `0_5_63`; accepted baseline `0_5_0`; Update 20 / S01.

Update 20 / S01 documents the conditional choice of Eclipse SUMO (external process, eventual single-client TraCI adapter) for microscopic traffic and Three.js (WebGL renderer) for presentation. Added a standalone standard-library Python evaluation harness that generates a synthetic four-arm signalized junction and identical seeded vehicle/pedestrian demand, runs two optional SUMO CLI trials and compares normalized position traces. The current simulator, protected signal controller, camera routes, existing network experiment service and production renderer remain unchanged. No SUMO, TraCI, Three.js or other new dependency installed or adopted.

Engine choice is conditional, not adoption. Before shadow integration, run the optional smoke scenario on a pinned Windows SUMO distribution and validate pedestrian path/crossing geometry, both traces and error handling. Before dependency adoption, inspect existing npm high-severity findings and proposed dependency tree, verify licenses and versions, and document remediation or explicitly accepted residual risk. Compare matched traffic and render workloads; retain rollback, independent safety rules and no physical actuation. No throughput, CPU/RAM, GPU, latency or safety superiority has been demonstrated. Update 21 can proceed with the existing simulator adapter and deterministic clock without new dependencies; Update 22 must wait for engine and security gates.

See [Patch 0_5_64](PATCH_0_5_64.md) and [engine evaluation](SIMULATION_ENGINE_EVALUATION.md).

---

# V0563 — Centralized frontend polling and cancellation

Candidate `0_5_63`; previous `0_5_62`; accepted baseline `0_5_0`; Update 19 / A04.

The existing useSerialPolling hook delegates single-flight task ownership to a small tested pollingScope core. Committed scope changes, disabling and unmount retire an AbortController; the current in-flight promise remains owned until settlement. Retired errors are suppressed, and migrated callers use isCurrent before publishing. apiClient propagates cancellation without logging it as a transport failure or substituting fallback data, preserving genuine API error codes/request IDs and legacy fallback behavior for other callers. Analytics reads use strict typed requests, filter-keyed results and explicit unavailable display; camera AI preview scopes by camera and active model; dataset label reads cancel on capture changes. No new dependencies, endpoints, backend, UI redesign or signal changes.

Cancellation is client-side and does not guarantee the server stops work. Existing zero-argument polling callers retain their legacy publication behavior until individually migrated; scope retirement suppresses hook-level errors but cannot prevent an unguarded callback from writing. AI preview context polling guards publication but its three underlying reads are not aborted. Genuine errors in analytics now show unavailable rather than fallback zero (intentional behavior correction). Full browser rapid-navigation, React lifecycle and owner Windows/ESP checks remain outstanding. No physical output authorized.

Executed the actual pollingScope and apiClient modules with a mocked Node 22 fetch/response test and strict isolated TypeScript compilation, both passed. Git blob hashes for these modules and the test must match the locally tested files. Full checkout unavailable (GitHub DNS failure reproduced); integrated React typecheck/build and full CI pending. Previous 0_5_62 full CI passed ([run 45579569473](https://github.com/henrywork059/AiTL/actions/runs/45579569473)). The new npm test is wired into CI after npm ci. No owner PASS.

Correction 19a (same candidate): [initial CI run 45580743596](https://github.com/henrywork059/AiTL/actions/runs/45580743596) passed compile/structure and reached the historical V059 regression, which incorrectly expected the pre-cancellation `fetchCameraInference(sourceId)` call. Updated the regression to verify signal forwarding, scope retirement, camera/model restart key and the guard before state publication; retained existing settings, model registry and region checks. No runtime source changed. Reproduced the obsolete predicate and checked all 11 current grouped frontend predicates directly against the actual parent source (12 checks including reproduction); these are source checks, not execution of the full Python test. Direct Git checkout remains blocked by DNS resolution. Corrective full CI, frontend runtime test, TypeScript/build and owner PASS pending. Do not advance until corrective CI passes.

Correction 19b (same candidate): [CI run 45591924618](https://github.com/henrywork059/AiTL/actions/runs/45591924618) passed compile, structure, full offline regressions (including corrected V059) and npm ci. The new frontend data-access harness failed before its assertions at `ts.ModuleKind.CommonJS`: the lockfile specifies native TypeScript 7.0.2, which does not provide the old JavaScript compiler API. Replace the harness loader with the locked tsc CLI, an isolated temporary CommonJS project (NodeNext), strict compilation of byte-identical source copies and cleanup in finally. All existing behavioral assertions are retained. Executed corrected harness locally with Node 22.16.0 and available TypeScript 5.8.3; passed strict compilation and mocked runtime checks. Verified all five staged Git blob hashes against tested files (test 6c7e3ca009f0e99be0d116ff9f0aae20c345cc38). Windows CI with locked TypeScript 7.0.2, integrated typecheck/build and owner PASS remain pending; no runtime or dependency changes. GitHub/npm DNS resolution is unavailable in the local environment. npm ci also reported two high-severity vulnerabilities without package/advisory details: investigate via npm audit before any new dependency adoption; do not assume a forced upgrade is safe. Reference: https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/ .

See [Patch 0_5_63](PATCH_0_5_63.md).

---

# V0562 — Source-qualified traffic observations

Candidate `0_5_62`; previous `0_5_61`; accepted baseline `0_5_0`; Update 18 / A03.

Selected-source analytics now preserve original source ID, explicit junction mapping, acquisition timestamp/frame and provenance in newly recorded flow events. Flow JSON returns per-source/junction/provenance summaries without cross-camera summation; historical aggregate records remain readable with unknown attribution. The additive traffic_observation projection reports sampled region occupancy, stationary waiting candidates and unavailable state with null metrics. The queue heuristic uses an 8-reference-pixel radius for at least 1000 ms in a configured waiting/queue zone, not calibrated speed or a verified traffic queue. New occupancy history samples retain attribution. Existing aggregate summaries, CSV columns, zones, selected-source architecture and virtual signal authority remain unchanged.

No simultaneous tracking or independent live observations for inactive sources; no unique-object fusion. Stationarity is sampled image-space evidence; unconfirmed objects may still be waiting, and region geometry/calibration are user configured. Lifetime is checked before tracking and before persistence/projection; concurrent source switching and inference remain nontransactional. Existing aggregate history and CSV retain legacy semantics. External uploads are not verified ESP observations. Physical lighting/speaker and actual ESP measurements remain blocked/outstanding.

Locally executed 18 isolated helper cases using stub camera/manager and identity interfaces; compilation passed and Git blob 88909a0b47fc7c427e46609ed430a21278e06c0d matches. Initial isolated test fixture had an incorrect nested retirement token and was corrected before the passing run. Full checkout unavailable due to GitHub DNS failure; new integration regression and full CI pending. Previous CI passed (run 45555018709). Windows/ESP owner PASS pending.

See [Patch 0_5_62](PATCH_0_5_62.md).

---

# V0561 — Scope selected-source tracking by camera and junction

Candidate `0_5_61`; previous `0_5_60`; accepted baseline `0_5_0`; Update 17 / A03.

The existing selected-source tracker now uses an internal scope of camera ID, explicitly matched junction (unmapped remains None), original image dimensions, provenance and acquisition generation/epoch. A scope change, frame-number reset or gap over five seconds starts new tracks; no identity is carried between sources or junctions. A bounded 256-source watermark prevents previously processed cached frames from advancing tracking after switching or active reset. Current same-frame threshold requests may annotate without advancing. Live callers supply immutable ObservationIdentity; expired/mismatched frames receive no tracking annotation, and tracking status endpoints suppress non-current scopes. The existing per-source frame timestamp and five-second freshness policy are reused. No inactive tracker continuation, new inference pipeline, cross-camera fusion, signal policy changes or new public fields. Existing flow events remain legacy aggregate history; independent traffic observation/flow semantics are next in Update 18. Watermarks are process-local and bounded, and an evicted source loses its replay history; no global unique-vehicle claim.

Locally executed the isolated TrackingContinuity helper: 16 targeted assertions plus a bounded-source loop; compilation passed. The helper's staged blob must match the locally tested hash. Full producer/route/tracker regressions were added but not run locally: GitHub DNS resolution failure reproduced. Previous candidate corrective CI passed ([run 45538583036](https://github.com/henrywork059/AiTL/actions/runs/45538583036)); current CI and Windows/ESP owner acceptance pending. Physical throughput/CPU comparison and lighting/speaker gates remain outstanding.

See [Patch 0_5_61](PATCH_0_5_61.md).

---

# V0560 — Separate ATL1 transport framing from camera lifecycle

Candidate `0_5_60`; previous `0_5_59`; accepted baseline `0_5_0`; Update 16 / A04.

Extract the existing ATL1 packet value, exact-length socket wrapper, encoder and decoder into `camera_tcp_transport.py`. The extracted class/function bodies are unchanged. `RemoteCameraService` imports the same symbols at its existing compatibility and monkeypatch seams; it retains socket opening/configuration, worker ownership, stop/join, cancellation, recovery, control requests and frame publication. `RemoteCameraManager` remains the sole registry/session-selection owner. No new transport, duplicate parser, API change, wire change, physical output or freshness policy change.

Three isolated regression groups passed (fragmented framing, socket shutdown, malformed/truncated packets); isolated Python compilation passed. The local test uses the existing 8 MiB frame-size constant in an isolated stub; full checkout could not be cloned because GitHub DNS resolution failed. Full candidate CI, actual ESP throughput/CPU comparison and Windows/ESP owner PASS remain pending. No performance improvement claimed. Previous 0_5_59 CI passed ([run 45518551845](https://github.com/henrywork059/AiTL/actions/runs/45518551845)).

Correction 16a (same candidate): [initial CI run 45531504572](https://github.com/henrywork059/AiTL/actions/runs/45531504572) passed compilation and structure, but stopped at `test_v0310_camera_pipeline.py` because the historical static test still expected `FRAME_MAGIC` in `remote_camera.py`. Updated it to check the extracted codec owner, header format, session import and decoder call; retained the firmware and session assertions. Extended the new transport regression to check compatibility-import object identity. No runtime source or wire protocol change. Reproduced the old predicate failure and checked all 43 corrected static predicates against eight actual files fetched from the parent commit. These checks are a direct source inspection, not execution of the Python scripts. A full local checkout remains unavailable (GitHub DNS resolution failure confirmed); new Python regression execution, full CI and owner/physical validation remain pending.

See [Patch 0_5_60](PATCH_0_5_60.md).

---

# V0559 — Unified camera observation identity

Candidate `0_5_59`; previous `0_5_58`; accepted baseline `0_5_0`; Update 15 / A02.

Internal immutable `ObservationIdentity` projects the existing camera frame's original source ID, PC receive timestamp, frame number, original image dimensions and provenance. Managed ESP frames carry the existing session generation and source retirement epoch; synthetic primary/mirrored frames carry the render's mode generation. Ordinary HTTP uploads are unverified external input. Selected cache promotion retains the same frame and identity. The inference cache uses the shared frame key without changing its semantics. Existing manager lifetime/freshness checks, public JSON, crosswalk detection dictionaries, source coordinates, and selected-source control boundary remain unchanged. Generation metadata records acquisition, not current eligibility; the manager's existing token remains authoritative. Recent valid cached physical frames may still be restored after mode switches with original identity/time, not re-timestamped. No simultaneous multi-junction fusion, physical output or firmware change.

Seven isolated contract assertions and isolated module compilation passed locally. New producer integration regression and existing freshness/safety regressions require full CI; local checkout unavailable (GitHub DNS blocked). Previous candidate CI passed (run 45517777657). Owner Windows/ESP PASS pending; baseline remains `0_5_0`.

See [Patch 0_5_59](PATCH_0_5_59.md).

---

# V0558 — Synthetic speaker preparation

Candidate `0_5_58`; previous `0_5_57`; accepted baseline `0_5_0`; roadmap Update 14 / H07.

The isolated `FakeSpeakerDemo` reuses the existing fake bench controller for a metadata-only demonstration of two predefined notices (`demo_attention`, `demo_accessibility`). Integer normalized volume 1–100% and duration 1–2000 ms are synthetic test bounds, not acoustic levels or certified limits. Explicit test arming is required; invalid or overlapping commands, acknowledgment faults, off, disconnect, generation changes and expiry clear the active notice. No audio playback, arbitrary speech, live route, UI, GPIO, network or firmware integration. Physical speaker integration is BLOCKED: hardware model, amplifier/driver, electrical specifications, acoustic limits, independent hardware fail-safe and controlled-bench authorization remain unconfirmed or unavailable. No acoustic or physical safety validation was performed. Physical lighting also remains blocked. Seven speaker and six lighting regressions passed locally (13 tests); isolated Python compilation passed. Previous candidate CI passed ([run 45515165289](https://github.com/henrywork059/AiTL/actions/runs/45515165289)). Current full CI and owner acceptance pending. See [Patch 0_5_58](PATCH_0_5_58.md).

---

# V0557 — Synthetic lighting preparation

Candidate `0_5_57`; previous `0_5_56`; accepted baseline `0_5_0`; roadmap Update 13 / H07.

The isolated `FakeLightingDemo` delegates binary synthetic pulses to the existing fake bench controller (integer duration 1–2000 ms, acknowledgment bound 100 ms). It is disabled by default, requires explicit test arming, and fails closed on invalid/overlapping requests, acknowledgment faults, disconnect, expiry and generation changes. Status is explicitly simulation-only and physical lighting remains unavailable. No live route, UI, GPIO, network or firmware integration. Physical integration is BLOCKED: lighting model, voltage/current requirements, driver/electrical interface and controlled-bench authorization remain unconfirmed; an independent hardware fail-safe is not implemented. No physical testing or electrical safety validation was performed. Six focused deterministic tests and compilation of the isolated sources passed locally; prior candidate CI passed ([run 45434249530](https://github.com/henrywork059/AiTL/actions/runs/45434249530)). Current full CI and owner acceptance pending. See [Patch 0_5_57](PATCH_0_5_57.md).

---

# V0556 — Fake-only bench output abstraction

Candidate `0_5_56`, previous `0_5_55`, accepted baseline `0_5_0`, roadmap Update 12 / H07.

The isolated bench output module is disabled by default, supports only an in-memory demo indicator and requires explicit test-harness arming. Bounded command leases, matched acknowledgment, timeout checks, disconnect and expiry fail closed. No physical output driver, endpoint, firmware or integration with live traffic control. Local 8/8 deterministic tests passed. Full CI/owner acceptance pending. See [Patch 0_5_56](PATCH_0_5_56.md).

---

# V0555 — Camera setup and connection workflow

Candidate `0_5_55`, previous `0_5_54`, accepted baseline `0_5_0`, roadmap Update 11 / H06.

Validate setup fields before requests, retain saved profiles on failed ESP probes, show source-qualified stale/error/retry status, discard outdated polls and ensure selected-camera status does not combine different devices during refresh. No new endpoints, firmware, registry schema or output commands. See [Patch 0_5_55](PATCH_0_5_55.md). CI and owner Windows/ESP acceptance pending.

---

# V0554 — Derived device capability contract

Candidate `0_5_54`, previous `0_5_53`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`. Roadmap Update 10 / H06.

Add a source-qualified, read-only `device_contract` for each saved ESP and simulation camera, reporting camera input availability, health, and explicitly unavailable lighting/speaker outputs. No new device registry, profile migration, output control or physical actuation. The selected camera's contract is derived from the current source-qualified summary. Existing API and file schemas are preserved.

Pure Python projection: 3/3 local pytest tests passed. CI [run 45425380717](https://github.com/henrywork059/AiTL/actions/runs/45425380717) passed the legacy registry integration, full offline tests, structure, TypeScript and build at commit 1840f9bc. Windows PC Studio/ESP hardware owner acceptance remains pending. See [Patch 0_5_54](PATCH_0_5_54.md).

---

# V0553 — Read-only camera endurance recorder

Candidate `0_5_53`, previous `0_5_52`, accepted baseline `0_5_0`, roadmap Update 09 / H05.

Added a standalone recorder using the existing per-source camera status API. CSV samples and a JSON evidence summary report settings, receiver FPS/age, sequence/reconnect counters and observed outage recovery. CPU/memory require an explicitly identified backend PID and optional psutil; absent data remain null. Exports default outside the Git checkout. No stream control or image decoding.

Local synthetic deterministic regression passed (3/3 tests); complete repository, Windows, frontend and physical ESP acceptance pending. [Patch 0_5_53](PATCH_0_5_53.md).

---

# V0552 — Camera transport diagnostics

Candidate `0_5_52`, previous `0_5_51`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`. Roadmap Update 08 / H05.

Use a monotonic receive clock for frame intervals and smoothed FPS; reset interval and source-sequence baselines on TCP reconnect. Count repeated wire frames without publishing them twice, retain cumulative sequence gaps and count detectable in-session source resets. Expose cached original-frame age, stale/connection state, counters and last error in the existing camera status response and compact detailed panel. All diagnostics are passive: no extra JPEG decoding or public-road output.

The sequence gaps counter counts inferred missing sequence numbers *within* a TCP connection, not IP packet loss or a guaranteed count across disconnects. Reconnect attempts are existing failure/retry attempts, not confirmed successful reconnects. Frame age is based on the original PC receive timestamp (not ESP acquisition latency). Stale means disconnected or older than 5000 ms while streaming; stale FPS is displayed as unavailable. Values reset on explicit stream start; no hardware endurance measurement or latency certification is implied.

Focused zero-argument regression added: `scripts/test_v0552_camera_transport_diagnostics.py`. A full repository checkout, Python regression suite, structure guard, frontend build, CI results and real ESP/Windows test were **not run/verified in this environment**. Owner PASS pending.

See [Patch 0_5_52](PATCH_0_5_52.md).

---

# V0551 — Emergency evidence and virtual network clearance

Candidate `0_5_51`, previous `0_5_50`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Preserve a released movement's two-second virtual clearance record even when the crossing receives a compatible new grant; overlapping release histories conservatively protect both movement types. Sanitize contradictory lamps even without configured links. Emergency confirmation requires two distinct fresh frame IDs from one source at least one second apart, correct model identity and current wall-clock freshness. Withdraw pending priority on lost confirmation, stale evidence, route removal or timeout; retain already committed phase durations and protected local transitions.

See [Patch 0_5_51](PATCH_0_5_51.md). Full Windows owner runner required; no physical output.

---

# V0550 — Stale-input virtual signal fallback

Candidate `0_5_50`, previous `0_5_49`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Adaptive camera observations use original source receive time, bounded by the shorter of the configured timeout and five seconds; missing, future, expired and explicit unavailable inputs are rejected. Replay cannot renew the same timestamp. Persistence is reset after stale/fixed/unavailable evaluations or an elapsed observation gap, even without polling. Unverified named classes are unavailable instead of assumed zero. Fused crosswalk policy observations use the oldest contributing view. Already-committed phase duration and protected transition sequence are preserved; no physical output.

See [Patch 0_5_50](PATCH_0_5_50.md). Full Windows owner runner and simulation acceptance required.

---

# V0549 — Reproducible offline regression execution

Candidate `0_5_49`, previous `0_5_48`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Use one Python offline regression runner in Windows and CI, with deterministic discovery, shared live/hardware exclusions and fail-fast subprocess exit handling. Focused changes to camera/inference/model or camera firmware conservatively run the full suite; missing/deleted tests or empty regression families also fall back to all. Fresh Windows setup targets Python 3.11 and checks native exit codes without replacing an existing venv.

See [Patch 0_5_49](PATCH_0_5_49.md). Full Windows runner still required for owner acceptance; shared offline checks do not start PC Studio.

---

# V0548 — Invalidate disconnected camera observations

Candidate `0_5_48`, previous `0_5_47`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Retire camera delivery before explicit stop, disconnect, reconnect, restart or session replacement. Clear only that source's latest image and increment its observation epoch. Background inference snapshots carry source/mode tokens; invalid or expired predictions are suppressed at completion, API read and virtual-observation forwarding. A mode-generation change invalidates pre-transition predictions, while fresh cached images may still be promoted with their original identity.

See [Patch 0_5_48](PATCH_0_5_48.md). Pull feature branch and run Windows runner with `-SkipUpdate`. Owner PASS pending.

---

# V0547 — Preserve ESP cached-frame identity

Candidate `0_5_47`, previous `0_5_46`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Cache one validated immutable CameraFrame per accepted ESP packet, with its original PC receive timestamp and a globally allocated frame ID. Selection, simulation return and background inference reuse the same object; stale caches remain rejected. Ordinary HTTP uploads still allocate and publish new frames. ESP wire sequence remains a transport diagnostic, not the application frame ID.

See [Patch 0_5_47](PATCH_0_5_47.md). Pull the feature branch and run the Windows runner with `-SkipUpdate`. Verify rapid camera switching, correct source/age, normal streaming and simulation return. Owner PASS pending.

---

# V0546 — ESP worker retirement and recovery

Candidate `0_5_46`, previous `0_5_45`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Guard retired-worker failure, join completion, receive counters/frame metadata and recovery using the worker stop-event identity. Serialize recovery with replacement ESP control commands and recheck ownership around each HTTP stage. Already-issued HTTP calls may finish before replacement control; their stale responses cannot publish state. A frame sink already in progress is not rolled back; cache/source provenance remains Update 03/04.

See [Patch 0_5_46](PATCH_0_5_46.md). Pull the feature branch and run the Windows runner with `-SkipUpdate`. Verify repeated start/stop, ESP reboot/recovery, simulation switching and normal preview. Owner PASS pending.

---

# V0545 — ESP TCP socket-open cancellation

Candidate `0_5_45`, previous `0_5_44`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Roadmap Update 01 / H02: After a blocking TCP open returns, recheck cancellation, worker event identity, streaming intent and simulation mode before publishing the socket or connection status. The existing finally block closes the returned socket and clears connection status only when it owns the active socket. This prevents a cancelled opener from replacing a new connection. Ordinary open, read and reconnect behavior, firmware, TCP framing, API shapes and signal behavior remain unchanged.

See [Patch 0_5_45](PATCH_0_5_45.md). Pull the feature branch and run the Windows runner with `-SkipUpdate`. Check repeated ESP start/stop, restart, simulation switching and normal reconnect. Owner PASS pending.

---

# V0544 — ESP TCP post-read cancellation boundary

Candidate `0_5_44`, previous `0_5_43`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Recheck the worker stop event and current simulation mode immediately after a blocking TCP packet read, before counting or publishing the returned packet. A normal complete packet and ordinary EOF retain their existing behavior. This is a narrow receive-loop boundary fix, not a guarantee of atomic cancellation across every worker or mode-transition path.

See [Patch 0_5_44](PATCH_0_5_44.md). Run the feature-branch Windows runner with `-SkipUpdate`; verify ESP stream start/stop, simulation switching, normal preview and recovery. Owner PASS pending.

---

# V0543 — Efficient bounded HTTP camera uploads

Candidate `0_5_43`, previous `0_5_42`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The legacy camera-upload endpoint now buffers accepted image bytes in one bounded bytearray rather than a list of network chunks. The 8 MiB limit, rejection details and strict MIME/image decoding are unchanged; ESP TCP streaming is unaffected.

Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`; see [Patch 0_5_43](PATCH_0_5_43.md). Confirm valid HTTP uploads and normal ESP/3D simulation behavior. Owner PASS pending.

---

# V0542 — Preserve ESP TCP performance while validating HTTP uploads

Candidate `0_5_42`, previous `0_5_41`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The prior image-decoding candidate affected the shared ESP camera hot path. This correction keeps complete image validation on legacy HTTP uploads while leaving ESP TCP JPEG ingestion at its previously tested low-overhead header check. Camera API errors, 3D simulation and signal safety remain unchanged.

Pull this feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. See [Patch 0_5_42](PATCH_0_5_42.md). Windows/ESP owner PASS pending.

---

# V0541 — Camera frame decoding integrity

Candidate `0_5_41`, previous `0_5_40`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The legacy HTTP camera receiver now rejects truncated or mislabeled PNG/JPEG uploads before they can replace the latest valid frame. An additional pixel-count bound prevents oversized decompression attempts. Existing 3D previews, signal policies and ESP transport are unaffected.

Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. See [Patch 0_5_41](PATCH_0_5_41.md). Windows/browser owner PASS pending.

---

# V0540 — Bounded HTTP camera uploads

Candidate `0_5_40`, previous `0_5_39`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The camera frame upload endpoint now stops consuming an oversized stream as soon as the existing 8 MiB image limit is exceeded. This prevents avoidable server memory use on oversized requests and retains existing status codes, response envelopes and source validation. This is an incremental camera-ingestion fix, not a change to the ESP camera transport or signal controller.

Run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` after pulling the feature branch. See [Patch 0_5_40](PATCH_0_5_40.md). Windows/browser owner PASS pending.

---

# V0539 — Shared 3D helper regression correction

Candidate `0_5_39`, previous `0_5_38`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Repair the outdated V0523 keyboard-regression assertion following the V0537 extraction of camera coordinate mirroring into `simulation3dMotion.ts`. The keyboard controls, four-view 3D presentation and simulator stay unchanged.

Update this feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. See [Patch 0_5_39](PATCH_0_5_39.md). Owner PASS pending.

---

# V0538 — Restore complete documentation

Candidate `0_5_38`, previous `0_5_37`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

This documentation repair restores the complete release history and local-testing guide. It retains the `0_5_37` fix that mirrors both 3D signal posts with Camera B/C/D and the prior volumetric vehicles, people and smooth reentry work. No runtime behavior changes.

Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. See [Patch 0_5_38](PATCH_0_5_38.md). Owner PASS remains required before baseline promotion.

---

# V0537 — Correct 3D signal placement across mirrored cameras

Candidate `0_5_37`, previous `0_5_36`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The live 3D signal posts now follow the same horizontal/vertical camera mirror transform as the simulated vehicles and pedestrians. This fixes misplaced posts in Camera B/C/D. The earlier car/SUV/van/bus models and smooth off-screen reentry remain.

Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. Inspect all four camera views, then confirm PASS before baseline promotion. See [Patch 0_5_37](PATCH_0_5_37.md).

---

# V0536 — Simulation layout regression compatibility

Candidate `0_5_36`, previous `0_5_35`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The V0535 application is unchanged. The legacy layout test now accepts cars, SUVs, vans and buses, while retaining no-banner/no-signal-overlay checks.

Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. Check the 3D vehicles and pedestrian reentry. See [Patch 0_5_36](PATCH_0_5_36.md). Owner PASS pending.

---

# V0535 — More realistic 3D agents

Candidate `0_5_35`, previous `0_5_34`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

Synthetic traffic now includes car, SUV, van and bus forms. Pedestrians have improved face, hair and clothing details, and no longer slide backwards across the 3D scene when recycled. Protected signals, physical cameras and source-image coordinates are unchanged.

Test the feature branch with `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`. Check all four camera viewpoints, pedestrian reentry and different vehicle shapes. See [Patch 0_5_35](PATCH_0_5_35.md). Owner PASS pending.

---

# V0534 — More dimensional 3D simulator

Candidate \`0_5_34\`, previous \`0_5_33\`, accepted baseline \`0_5_0\`, branch \`feature/interactive-3d-simulation\`.

Cars now have cabins, body walls and wheels; pedestrians stand upright with heads and limbs. Vehicles reentering from off-screen no longer appear to race backwards along the roadway. Simulation safety, 2D capture/editor coordinates and physical cameras are unchanged.

Test the feature branch with `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate`; check all four camera viewpoints, orbit, zoom, pause and reentry. See [Patch 0_5_34](PATCH_0_5_34.md). Explicit owner PASS pending.

---

# V0533 — Validate explicit simulation tools control

Candidate `0_5_33`, previous `0_5_32`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

The V0532 UI remains unchanged; only a regression assertion is corrected to recognize that the dashboard redirect occurs when tools are hidden, not when shown. See [Patch 0_5_33](PATCH_0_5_33.md). Pull the feature branch and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` from the repository root; default runner targets `main`. Windows owner PASS pending.

---

# V0532 — Hallmark sidebar accessibility and clarity

Candidate `0_5_32`, previous `0_5_31`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`.

Simulation tools now use an explicit sidebar button with a pressed state rather than making the whole branding area clickable. Redundant version/tagline and legacy eyebrow copy are removed; version remains in the status bar and navigation behavior is unchanged.

**Test feature branch:** pull `feature/interactive-3d-simulation`, then run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` from the repository root. The default runner targets `main`. Inspect both light and dark appearance, narrow widths and simulation-toggle click/keyboard behavior. See [Patch 0_5_32](PATCH_0_5_32.md). Explicit owner PASS pending.

---

# V0531 — Align legacy simulation structure regression

Candidate `0_5_31`, previous `0_5_30`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

The V0418 camera/region structure regression expected old one-argument vehicle/pedestrian movement calls. After `0_5_30` introduced one shared protected signal phase per simulation step, that old assertion failed CI even though the simulation behavior was intentionally updated. The test now checks the **shared phase lookup and both phase-aware movement calls**. No application runtime or API code changed in this repair; the optimization and physical-output restrictions remain intact.

**Feature-branch owner validation:** pull `feature/interactive-3d-simulation`, then run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` from repository root. Default runner is `main`-only. See [Patch 0_5_31](PATCH_0_5_31.md) and [Local Testing](LOCAL_TESTING.md). Explicit owner PASS pending.

---

# V0530 — Shared protected simulation phase snapshot

Candidate `0_5_30`, previous `0_5_29`, accepted baseline `0_5_0`; branch `feature/interactive-3d-simulation`.

The 50 ms simulation integrator now evaluates the existing protected signal controller **once** per substep and uses that same phase for both vehicle and pedestrian movement. Previously the same controller was queried separately for each movement type. Existing queue/WALK restrictions, clearance phases, simulated camera frames and 3D viewing behavior are retained. This is a software simulation optimization; physical signal outputs remain disabled.

**Validate the feature branch:** pull `feature/interactive-3d-simulation`, then run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` from the repository root. The default runner targets `main`. See [Patch 0_5_30](PATCH_0_5_30.md) and [Local Testing](LOCAL_TESTING.md). Owner PASS pending.

---

# V0529 — Efficient mirrored simulation camera views

Candidate `0_5_29`, previous `0_5_28`, accepted baseline `0_5_0`, branch `feature/interactive-3d-simulation`. Simulated camera B/C/D now use the current rendered BGR canvas instead of re-decoding the canonical PNG. Image geometry, 3D scene, AI input, and virtual signal protections are unchanged. No physical control is enabled.

**Test this feature branch:** explicitly pull `feature/interactive-3d-simulation` and run `& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` from the repository root. The default runner pulls `main` and refuses a feature branch. See [Patch 0_5_29](PATCH_0_5_29.md) and [Local Testing](LOCAL_TESTING.md); owner PASS pending.

---

# V0528 — Emergency evidence after camera reconnect

Candidate `0_5_28`, previous `0_5_27`, accepted baseline `0_5_0`. Trust strictly newer source timestamps for emergency-evidence freshness even if a camera reconnect resets its frame counter. A negative reconnect frame clears older ambulance evidence, while equal/older timestamp replays remain rejected. Confirmation still requires two distinct positive observations at least one second apart from the same camera; protected virtual traffic signals and disabled physical outputs are unchanged.

---

# V0527 — Late inference shutdown guard

Candidate `0_5_27`, previous `0_5_26`, accepted baseline `0_5_0`. Discard late inference results when stop is requested, preventing a model call that finishes after the bounded worker shutdown from repopulating cleared per-camera caches or publishing obsolete Crosswalk observations. The prior duplicate-worker guard, normal inference behavior and disabled physical outputs remain unchanged.

---

# V0526 — Inference worker shutdown safety

Candidate `0_5_26`, previous `0_5_25`, accepted baseline `0_5_0`. Preserve a live inference worker reference after its 2-second bounded shutdown join expires; subsequent start attempts cannot create parallel inference threads while the prior worker is running. Clear cached observations as before; no changes to inference results, traffic signals or physical outputs.

---

# V0525 — Per-camera inference diagnostics

Candidate `0_5_25`, previous `0_5_24`, accepted baseline `0_5_0`. Expose measured per-camera inference latency, source frame age and freshness in the existing inference response and Camera AI Preview. Diagnostics are per-source and never fabricated; stale/mismatched-model frames are unavailable for AI overlay. Existing signal decisions and physical-output restrictions are unchanged.

---

# V0524 — Multi-camera source freshness

Candidate `0_5_24`, previous `0_5_23`, accepted baseline `0_5_0`. Harden existing per-source background inference: discard repeated or out-of-order camera samples independently, allow frame-number resets only with newer timestamps, and prevent detection-cache reuse across reconnects. Existing simulation/real frame routing and selected-source traffic state remain distinct.

---

# V0523 — Keyboard-accessible 3D camera

Candidate `0_5_23`, previous `0_5_22`, accepted baseline `0_5_0`. The existing 3D viewport supports keyboard orbit/tilt, zoom and view reset with a visible focus indicator. This is a view-only enhancement: simulator agents, image-coordinate regions, AI detections and ESP camera feeds are untouched.

---

# V0522 — Disconnected/conflicting network safety

Candidate `0_5_22`, previous `0_5_21`, accepted baseline `0_5_0`. Virtual network signals now fail closed on contradictory lamp/phase data and hold a connected movement red when a conflict-linked neighbor's signal state disappears. Existing clearance and priority rules are retained; no physical signal output.

---

# V0521 — Same-source ambulance confirmation

Candidate `0_5_21`, previous `0_5_20`, accepted baseline `0_5_0`. Emergency evidence must include two distinct valid, positive camera frames at least 1,000 ms apart from the same source. Positive observations from different camera views alone never confirm a route. Existing protected phases and hardware-disabled behavior are unchanged.

---

# V0520 — Candidate CI automation

Candidate `0_5_20`, previous `0_5_19`, accepted baseline `0_5_0`. Windows GitHub Actions runs Python compile, project structure, offline regressions and frontend typecheck/build on the feature branch. Local Windows smoke and ESP checks remain pending; no traffic-signal runtime behavior changes.

---

# Start Here — V0519 (ambulance evidence confirmation candidate)

**Candidate:** `0_5_19` | **Previous:** `0_5_18` | **Accepted baseline:** `0_5_0` | **Branch:** `feature/interactive-3d-simulation`.

Emergency priority now requires two distinct, fresh ambulance-positive source frames at least one second apart by frame timestamps. Re-reading one frame, updating another camera, or using synchronized views of one event cannot count as a second observation. Missing/stale coverage, model changes, and a newer negative frame clear confirming evidence. Signal requests remain opt-in, conflict-checked, bounded to 30 seconds and simulation/virtual only; hardware actuation stays disabled.

Run the deterministic emergency regressions, then from the repository root run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate` on the feature branch. Windows startup/camera validation and owner PASS remain pending.

---

# Start Here — V0518 (3D status nullability repair)

**Candidate:** `0_5_18` | **Previous:** `0_5_17` | **Accepted baseline:** `0_5_0` | **Branch:** `feature/interactive-3d-simulation`.

The frontend typecheck found three nullable `scene` references in the 3D preview status panel. `0_5_18` uses the already null-checked `activeScene` value for countdown and agent totals. No backend, signal, or camera behavior changes.

From the AiTL repository root, update the feature branch (do not switch to main), then run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1" -SkipUpdate`. Full Windows startup/visual test and owner PASS pending.

---

# Start Here — V0515 (interactive 3D simulation previews)

**Candidate:** `0_5_15` | **Previous:** `0_5_14` | **Accepted baseline:** `0_5_0`. Work is on `feature/interactive-3d-simulation`, not `main`.

Enable the existing top-left **AI Traffic Light** simulation visibility toggle, then start the PC simulation. All *live simulated camera previews* are now 3D: Camera Settings, Camera Sources, Crosswalks (Side A/B), Crosswalk Region Editor, Camera AI Preview and Dataset Capture. Use drag-to-orbit, wheel/slider zoom, Top and Reset in normal 3D views. Crosswalk Region Editor opens in 3D perspective; select **Edit regions** for the coordinate-aligned 3D overhead view and editable vertices; saved A/B geometries and AI counting stay unchanged. Camera AI Preview overlays existing detection/region coordinates onto its 3D world plane. Real ESP streams are still video, and captured training images stay the original synthetic PNG to avoid corrupting model training and labels.

From your AiTL repository root after switching to the feature branch, use `powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1" -SkipUpdate`. Do not run the normal main-pulling updater while on a feature branch. Check the backend regression, TypeScript/Vite build, and simulation visual behavior. Owner PASS pending.

---

# Start Here — V0514

**Current candidate:** `0_5_14` | **Previous candidate:** `0_5_13` | **Accepted baseline:** `0_5_0`.

**Network coordination (same candidate):** In Traffic → Network, edit each saved link's **Conflicting movements** checkboxes. Select only movement combinations that physically intersect (source/destination vehicle or pedestrian). Virtual crosswalk controllers pause blocked phase timers and display coordinated red holds/reasons; once the other crossing clears, a 2 s interlock gap applies. Set the optional emergency route direction if an ambulance should request protected vehicle time at the next crossing. No physical lights can be controlled.

**Fix:** The prior preview nullability repair is retained: camera resolution lookup now allows missing camera status. Candidate `0_5_13` could not start because its release bundle had stale/missing documentation and the frontend version label. `0_5_14` completes that bundle without additional runtime changes.

**Test (PowerShell at `D:\AiTL`):**

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\AI_Traffic_Light\scripts\update_test_run.ps1" -ChangedTests
```

Confirm structure/version validation, TypeScript/Vite build, backend /health, launch, and Camera AI Preview (available/unavailable camera). The signal preview remains simulation/virtual only; neither adjacent-crosswalk conflict coordination nor physical traffic-light actuation is enabled. Owner PASS pending.

---

# Start Here — V0512

**Current candidate:** `0_5_12` | **Previous candidate:** `0_5_11` | **Accepted baseline:** `0_5_0`.

**Emergency routing:** Traffic → Network → select a connection → choose **Emergency vehicle route: A→B or B→A**. The default is Off. Two new ambulance-class detection frames spanning at least one second can ask the next crossing's software-only controller for a bounded vehicle-green extension. Pedestrian clearances are not skipped. No physical traffic-light outputs are commanded.

**What changed:** The shared AI inference worker automatically forwards each saved camera's latest detections into its assigned Crosswalk's **independent simulation** controller. Assign cameras and draw Side A/B regions in Crosswalks. Live Signal Adjustments now lists those physical regions for class-based rules (including ambulance/wheelchair only if your loaded model recognizes them). Network shows per-crosswalk counts, camera coverage and signal adjustments.

**Two views:** If a physical region has polygons for both cameras and both frames are fresh and synchronized within 2 seconds, counts are averaged per class. A valid single view uses its count; disconnected/stale frames are unavailable, never interpreted as zero. Region data is snapshot occupancy, not throughput or identity matching.

**Real ESP cameras:** When camera simulation is off, fresh ESP camera AI can update a software-only virtual signal controller. Network labels it virtual (not a physical traffic light). The virtual controller becomes unavailable when detections stop.

**Safety:** Crosswalk regions are not yet typed as waiting/crossing/vehicle queue, so only class-region occupancy triggers can be accurately derived. Slow-walking, waiting and vehicle-queue metrics require explicit region roles/tracking before automatic live activation. Independent controllers remain simulation-only; Network adjacency does not authorize coordinated signals or real hardware actuation.

**Test:** From repository root run:

```powershell
& ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1"
```

Run full regression, TypeScript/Vite, backend health, simulation, two-camera AI preview and signal tests; owner PASS pending. Existing legacy traffic and global signal APIs unchanged.

---

# Start Here — V0511

Current candidate `0_5_11`; previous `0_5_10`; owner-accepted baseline `0_5_0`.

**Network:** Every saved crosswalk now has its own isolated *simulation-only* signal controller and status, readable at `GET /api/traffic/crosswalk-signals`. Signal indicators on crosswalk boxes read these states separately; configured Network links list neighbors only.

**Limits:** Controllers share default timing and scenario definitions but not runtime phase, observations or test inputs. They do not yet automatically receive all per-crosswalk camera detections and do not coordinate movements. Crosswalk topology defines connection, not whether movements conflict. Existing legacy simulation and traffic APIs remain unchanged; no physical signal control.

**Test:** Run `& ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1"` from the repository root, then inspect multiple crosswalks in Network and verify no source-state copying. Full Windows/hardware testing and owner PASS pending.

---

# Start Here — V0510

Current **candidate `0_5_10`**, previous candidate `0_5_9`, owner-accepted baseline `0_5_0`.

**Traffic menu:** New **Traffic Light Settings** and **Live Signal Adjustments** appear after Network. Traffic Light Settings saves protected default phase times using the existing signal profile and signal-rules endpoint. Live Signal Adjustments adds disabled-by-default ranked scenario templates for ambulance-class priority requests, emergency vehicle-green extension, pedestrian/vehicle crowd responses, pedestrian near-end clearance and wheelchair-class accessibility extension. Class-based conditions only work if the active detector, active legacy region and current selected-source traffic observations actually support them; missing observations suppress rules.

**Network:** Each crossing box displays miniature vehicle/pedestrian lights. Only a crossing with a matching source and an active **simulation** signal has a displayed phase/countdown. Other crosses show **No verified crosswalk signal**. A rule winner at one crossing can be shown to a directly connected neighbour as **advisory only / not applied here**. Saved Network connections do NOT establish movement conflicts or safe controller links, so neighbour phase commands are not implemented. There is no emergency flashing green or independent hardware control.

**Validation:** run the full repository runner from your repo root:

```powershell
& ".\\AI_Traffic_Light\\scripts\\update_test_run.ps1"
```

Verify timing save/reload, rules (including disabled templates), safe signal phase transitions, Network labels and existing camera/network flows. This is a **partial implementation**. Full validation and owner PASS are pending; accepted baseline remains `0_5_0`.

---

# Start Here — V059

Current candidate `0_5_9`, previous candidate `0_5_8`, owner-accepted baseline `0_5_0`.

**Sidebar:** Traffic is now above AI. AI contains AI Models and Camera AI Preview. The Settings page is removed from navigation, while existing settings API and persisted values are preserved.

**AI Models:** Upload an Ultralytics-compatible `.pt` model with a unique ID (limit 200 MiB), load it, set a default or delete an inactive model. Only one loaded model serves all cameras. Detection confidence and the global target inference interval (100–2000 ms slider) are saved here.

**Camera AI Preview:** Choose any registered camera, including saved ESP streams and simulation camera pairs. See its fresh frame, model box/class/confidence overlays and its existing Crosswalk region polygons (Side A/B coordinates). A separate table shows current counts by region and detected class. Camera preview selection does not change the app's active camera selection. Each object is assigned to at most one overlapping region in this preview.

**Limits:** The inference worker runs the single loaded model over fresh camera frames without queuing old frames. Requested intervals are best-effort. Camera AI Preview is separate from existing selected-source traffic analytics/tracking and signal control; there is no cross-camera identity deduplication or public-road traffic authority.

**Run and test:**

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1"
```

The accepted baseline remains `0_5_0`; V059 is not accepted until owner PASS.

---

# Start Here — V058

Current candidate `0_5_8`, previous candidate `0_5_7`, owner-accepted baseline `0_5_0`.

**Navigation:** Operate now shows Dashboard, Camera Settings and Camera Diagnostics. The new **AI** group contains **Camera AI Preview** and **AI Models**. Camera AI Preview replaces the former AI Detection navigation item, reusing its live inference route. AI Models reuses the former Model Registry route and existing backend model APIs. Model loading/unloading and persistent default confidence are configured there. Camera AI Preview is read-only with respect to model selection, has a session-only confidence slider, and does not display mocked detections as real.

**Network:** Drag from a numbered edge label on one crossing directly onto a numbered edge label on another. The temporary line follows the pointer, and releasing onto a valid destination adds the connection to the draft. Use Save network to persist. Crossing title drag still repositions a box; Save network persists both. Click/keyboard activation of two edge labels also supports connection without a pointer. Existing junction advanced tools, topology schema and signal behavior are unchanged.

## Previous V057

Current candidate `0_5_7`, previous `0_5_6`, accepted baseline `0_5_0`.

**Traffic → Crosswalks** is above **Traffic → Network**. Save a crossing and it automatically appears as a draggable Network box. Select a crossing and its numbered edge 1–4, choose a destination crossing/edge, click Connect crossings, then Save network. Saved camera health is visible for all assigned sources. AI counts are provided only for the currently inferred camera; unobserved crossings are clearly marked. Existing junction topology is preserved under Advanced junction configuration (existing).

## Previous V056

Current candidate `0_5_6` (previous `0_5_5`; accepted baseline `0_5_0`).

**Region Editor:** Add a logical Region 1 once, then switch between Side A and Side B to draw two different polygons for that same physical region. Its name is shared, backend IDs are hidden, and **Save regions** persists both polygons. Older side-scoped regions remain valid and are not silently paired. The backend counts only the active inferred camera; A/B observations are identified separately and cannot be summed without de-duplication.

## Previous V055

Current candidate `0_5_5`, previous candidate `0_5_4`, owner-accepted baseline `0_5_0`.

V055 updates two stale offline regressions (Camera Settings structure and historical V0418 Region Editor side-switch behavior) to reflect existing implemented code. No application runtime code or camera/region data is changed. Use the existing Windows runner to validate all regressions, frontend build and smoke before acceptance.

## Previous V054

Candidate `0_5_4`, previous `0_5_3`, accepted baseline `0_5_0`. The Region Editor creates distinct Side A/B regions and supports an editable backend ID; Save regions persists them. Per-class detection counts are exposed for the active camera only.

## Previous V053

Current candidate `0_5_3`, previous candidate `0_5_2`, accepted baseline `0_5_0`.

V053 repairs V052 release metadata so the update runner can proceed. The Region Editor Save regions button introduced in V052 is unchanged. Toggle the top-left AI Traffic Light panel to show or hide simulation options; default is hidden. The toggle does not stop existing simulation or modify saved assignments.

## Previous V0501 candidate

Current candidate `0_5_1`, accepted baseline `0_5_0`.

## Previous stable release


Current stable release `0_5_0` (previous `0_4_24`); owner-accepted stable baseline `0_5_0`.

The owner confirmed PASS for V0424 and requested the next stable version. V050 is a release-label/documentation promotion of that accepted implementation, with no app, backend, hardware, signal, API or data changes.

V0424 combines each Crosswalk Side A/B camera selector and connection state into one section per side, arranged as two columns above the schematic (stacked on narrow screens). The duplicate status rows and bottom Side B picker are removed. Camera assignment, simulation, regions and V0423 translucent fills are unchanged.

V0423 restores light translucent mint fills (10%) to ordinary Crosswalk regions and pale cream fills (22%) to selected regions, retaining their bright dashed outlines, draggable vertices and visible camera feed; legacy editor matches. Live AI/simulation overlays remain clear. V0422 standardized responsive panel/text alignment and used fully clear selected region interiors with bright outlines. V0421 adds a second selectable saved simulation camera pair (C/D) while retaining Pair 1 (A/B). V0420's pale selected-region fill was superseded by V0422's fully transparent interior and emphasized border. V0419 fixes a duplicate-selector regression test assumption without changing runtime code. V0418 adds clickable Saved cameras, Side A/B toggle buttons, an unannotated cars-and-people simulation, centered status pills, and a pre-patch code archive. V0417 makes region polygon interiors fully transparent while keeping outlines and edit handles. V0416 removes the unused Traffic Zones page and uses Regions terminology throughout the interface while preserving storage/API names. V0415 slightly darkens the dark-mode canvas to #444557 while preserving the accepted sidebar and panel palette. V0414 removes obsolete sidebar assumptions from the historical V0409 regression; V0413 retains the sidebar visual contract. V0413 gives the sidebar quiet slate selection, muted section labels and thin dividers; mint remains reserved for functional emphasis. V0412 corrects a false Junction card layout test assertion by selecting the latest matching CSS rule instead of an earlier grouped rule; V0411's actual UI is unchanged. V0411 restructures Junction Network cards into a separate title bar and centered data with labels 1–4 on the four sides, plus fluid text. V0410 fixes two Camera Settings TypeScript type errors with no behavior or theme change. V0409 applies the slate/mint palette, boxed sidebar headings and inside-card junction edge labels. V0408 verifies the system-Python Uvicorn child directly under AiTL's virtualenv parent (as observed in the Windows process trace). V0407 improved recognition of the Windows Uvicorn reload worker that can own port 8000 during an update. V0406 fixes two stale Junction Network test assertions without changing runtime UI behavior. V0405 adopts the #57FFED dark theme and selected-state indicators. V0404 fixes the outdated structure check blocking the V0403 startup tests; the new palette remains unchanged. V0403 refines shared UI styles without changing the current camera, crossing or junction logic. V0402 fixed a stale Crosswalk regression assertion; functionality from V0401 is unchanged. Camera Settings saves two mirrored simulated cameras. Crosswalks displays numbered edges and can assign the pair to Side A and B. Junction edge labels no longer cover node content, and dragging retains its initial pointer offset. Camera Sources and the old Zone Editor are hidden legacy routes; Traffic → Zones is reserved and intentionally empty.

## Assign crosswalks to junction edges

1. Define your crossings under **Traffic → Crosswalks**.
2. Open **Traffic → Junction Network** and select a junction. Click any **1, 2, 3, 4** label directly on the junction card.
3. Under **Crosswalks by edge** in the inspector, choose a saved crosswalk for the selected side (or **No crosswalk** to clear it). Repeat for the other sides.
4. Click **Save network**. Refreshing or restarting preserves edge assignments. Deleted crosswalks show a missing ID until explicitly corrected.

The numbered labels identify junction connection points regardless of orientation; connections are configuration-only and do not issue signal commands.

## Update and test

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -ChangedTests
```

Validate UI and full runner before PASS; accepted baseline remains `0_5_0`.
