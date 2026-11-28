# 0_6_1 — Update 30 dashboard/device software-qualified candidate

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
