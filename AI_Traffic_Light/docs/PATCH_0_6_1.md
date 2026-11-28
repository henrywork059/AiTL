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

---

# Historical 0_6_1 candidate qualification — before stable promotion

Candidate `0_6_1`; previous version `0_6_0`; passed baseline `0_6_0`. Owner PASS pending. Feature branch only; main remains accepted stable 0_6_0. Update 30 software scope is closed at the qualified implementation HEAD `9f605a7a1e775d5649a0954ea05216f40a7f4b83`; physical Windows/two-ESP acceptance remains separate. This candidate retains concurrent post-baseline development and negative evidence already on that branch; it does not qualify other roadmap objectives by association.

## Verified evidence

Exact implementation standard CI [46155774666](https://github.com/henrywork059/AiTL/actions/runs/46155774666) and Windows browser CI [46155774623](https://github.com/henrywork059/AiTL/actions/runs/46155774623) passed all steps. Prior standard CI [46155509088](https://github.com/henrywork059/AiTL/actions/runs/46155509088) and Windows CI [46155509179](https://github.com/henrywork059/AiTL/actions/runs/46155509179) passed on 6abde9c08ef6e10b17d9d064c7c5c203f72926b7. Independently downloaded [browser archive 15268100013](https://github.com/henrywork059/AiTL/actions/runs/46155774623/artifacts/15268100013): SHA-256 5a91f911d524bd115ec96833ee319c8fb6b28156a868bd28a7116cc514902dff matched; all 16 ZIP members passed CRC. Independently inspected actual dashboard/cameras 1440×1000 and diagnostics 600×900 screenshots. Camera A with original IP retained, simulation pair saved, no false live preview after failed start, explicit error visible; dashboard independently shows 2 saved ESPs, 1 connected and 1 fresh physical-frame fixture, with unavailable pipeline/validation separate; wrong diagnostic identity rejected. Actual browser assertions, TypeScript/build, 15 source/frame admission cases, offline backend regressions, seeded network evidence verification and dependency audits passed. Synthetic HTTP fixtures and fake device sessions, not actual physical measurements.

## Scope and limitations

Software changes since prior stable include the Update 30 device/dashboard work: strict status and mode acknowledgments, separate stale/unavailable states, selected camera frame admission, fresh identity checks, diagnostic selection and report ownership, dashboard device health, save/connect/start/stop/disconnect confirmations, confirmed profile removal, and mirrored simulation pair creation and failed-start recovery. Existing APIs, saved registry schema, legacy default, protected transition interlocks and physical-output prohibitions unchanged. The browser transition fixture exercises the real Camera Settings component and strict API helper, not the complete production App/hardware path. Diagnostic preflight is not an atomic cross-client lease. A historical mode error remains visible in the final browser fixture after source recovery; it is not a fresh failure or proof of hardware behavior. Local checkout unavailable (DNS); CI executed the actual test suites. Physical calibration, replacement default migration (S04), trained detector absolute qualification, six reserved holdouts and resource/owner gates remain unchanged; no new research or actuation.

## Owner verification

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
Remove-Item Env:MESH_SUMO_SHADOW -ErrorAction SilentlyContinue
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Expected label: `0_6_1 Candidate`. Verify existing saved profiles/regions, independent camera selection, stale/unavailable preview, connection retry and disconnect preserving saved settings; test two actual ESPs and simulation enter/exit on the authorized owner Windows PC separately. No physical signal output. Do not infer owner PASS from CI. Exact candidate metadata commit CI must be checked separately; implementation CI is not its result.


## Update 32 — independent software scope closure (same candidate 0_6_1)

Update 32 independent isolated simulation workspace software scope is qualified and closed at exact implementation HEAD `d0063192ed5c9ee8ffa5263c778dd5909f416522`. Standard CI [46156955212](https://github.com/henrywork059/AiTL/actions/runs/46156955212) and Windows browser CI [46156955313](https://github.com/henrywork059/AiTL/actions/runs/46156955313) passed every step. Previous standard CI 46156668693 and earlier 0_6_1 release CI 46156161796 passed. Retain the failed browser run 46156668689: test selected already-active B rather than changing source; corrected B-to-C assertion passed, without weakening the production guard. Browser archive [15268146900](https://github.com/henrywork059/AiTL/actions/runs/46156955313/artifacts/15268146900) independently downloaded; SHA-256 cd5d8f1982bc4020810566231496244d6ade978a4bf005751f3a0b789f04eb7b matched, all 18 ZIP members CRC clean. Actual 1440x1000 desktop and 600x900 narrow screenshots independently inspected: view D, unobstructed synthetic canvas, wrapped controls, applied native/compact/busy/adaptive seed 99, paused at 5.0 s, requested pedestrian walk versus applied no new entry, separate evaluation coordinate plane. Timeline header visible on narrow screen; rows lie below the captured viewport, verified by actual browser assertions rather than visual inspection alone. Standard offline/seeded evidence suite, dependency audit, TypeScript/build, real-clock desktop/narrow cases, four transforms, reset, view-switch playback retirement, draft editor retirement, failure/recovery and WebGL fallback all passed. Executed software with synthetic API fixtures, not actual SUMO motion/performance or physical tests. No new engine/default, firmware, saved-data format or physical authority. Replacement-dependent full Update 32 acceptance remains gated by S04; retain IN PROGRESS row with independent software scope closed. Numbered table remains 29/39 delivered; no other update started. Candidate 0_6_1, baseline 0_6_0 and owner PASS pending unchanged.
