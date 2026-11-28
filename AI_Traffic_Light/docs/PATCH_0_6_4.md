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

---

# Historical 0_6_4 candidate qualification — before stable promotion

Candidate `0_6_4`; previous version and passed baseline `0_6_3`; owner PASS pending. Feature branch only. Exact implementation HEAD `ffba4c56aa70ad0b747fcb1335206dc7cb9eed03`: [standard CI 46169431177](https://github.com/henrywork059/AiTL/actions/runs/46169431177), [native SUMO CI 46169431179](https://github.com/henrywork059/AiTL/actions/runs/46169431179), and [Windows browser CI 46169431214](https://github.com/henrywork059/AiTL/actions/runs/46169431214) all passed.

Preserve camera-workspace ownership, generation, current tick and draft settings across A/B/C/D view changes. Existing playback and region-draft retirement, explicit exit release, lease expiry, stale-frame rejection and legacy isolation remain intact. Clarify normalized stationary-approach versus historical legacy waiting metrics without changing calculations or schemas. Four-view ownership/pause/resume/advance/capture identity and backend rollback regressions passed. Browser tests use synthetic API fixtures; actual native HTTP and renderer trials remain separate evidence.

The bounded Update 28D functional software scope is qualified at the implementation SHA; full Update 28/S04 migration remains open (29/39 numbered roadmap updates delivered). Candidate metadata closure CI and owner Windows acceptance remain pending. Legacy default, saved data, negative evidence, six reserved holdouts, detector research freeze, mandatory migration gates and physical-output restrictions unchanged. No production equivalence or physical safety qualification. No other objective started.

## Evidence and retained limitations

Independently downloaded [browser artifact 15273570999](https://github.com/henrywork059/AiTL/actions/runs/46169431214/artifacts/15273570999) SHA-256 `3e88c37616426f10f03411ae60de264746f3b22495f7501ca3334e9fa0859045` (18 ZIP entries), [network artifact 15273591056](https://github.com/henrywork059/AiTL/actions/runs/46169431177/artifacts/15273591056) SHA-256 `5b55c438aafbba31ab7a6c89e9f77f5041c5c67f55e315f38c24a13dfd1a663a` (44 entries), and [native artifact 15273093740](https://github.com/henrywork059/AiTL/actions/runs/46169431179/artifacts/15273093740) SHA-256 `0448c131045495b9bd94dfb257d82e772a508b43266ea6a1e130424876fc29d0` (375 entries). All digests match and ZIP integrity checks passed. Browser logs confirm integration and offline native API regressions; desktop/narrow simulation screenshots inspected in previous qualification turn. No dedicated screenshot of every ownership transition. Native standard and midblock actual capture screenshots visually inspected: seed 42, 40 simulated seconds, 14 and 11 agents respectively. Independently checked two HTTP native capture ZIPs and standard/compact/wide midblock capture ZIPs: retained hashes, exact generation/tick/layout/source metadata, detector exclusion, 1280x720 dimensions and exact mirrored RGB pixels across four views. Both native HTTP rollback runs report success; saved policy/zone bytes unchanged in all four arms (400 scene and 400 frame reads each). Legacy mean frame read 1.931/1.619 ms, native 20.466/20.471 ms; native working sets 187265024/187416576 bytes versus legacy 86843392/87089152. Replacement and migration flags false. CI independent audit reports 20000 normalized samples, 11 captures, 44 coordinate views, 556 assignments, 154 outlines and 3 tamper rejections; no calibrated production geometry. Independently recomputed queue integrals from 1200 timeline ticks per midblock seed-42 normal arm (0.2 s, 240 s): fixed vehicle/pedestrian wait 187.6/99.4 agent-s, adaptive 136.4/135.0 agent-s; pedestrian crossings 42/37, censored visits 0/5; severe braking samples 2/0. Retain negative outcomes, distinct demand and metric semantics, no owner resource budget, no physical validation. The preexisting SUMO workflow generated its unscored cohort and ran palette-only controls; no trained model scoring or reserved holdout analysis performed for this qualification. No additional research initiated.

## Owner test

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_4 Candidate`. In Camera Sources, open Native evaluation camera with the opt-in native runtime enabled, start a session, advance, switch A/B/C/D, verify identical generation/tick and draft settings; pause/resume and advance; inspect capture identity; exit and verify release and unchanged legacy camera/region settings. Check native failure/lease expiry and explicit rollback; never enable physical outputs. Compare normalized and historical metric labels without treating them as equivalent. Owner PASS and exact closure CI are required before promotion.
