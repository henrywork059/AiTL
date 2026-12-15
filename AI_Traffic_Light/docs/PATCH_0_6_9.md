# 0_6_9 — Detailed camera controls and SUMO startup guidance

Candidate `0_6_9`; previous version `0_6_8`; passed baseline `0_6_5`; owner PASS pending. Main only.

Starting main HEAD `40298bef0487c5f4bd16546db2b98a7ef486a10b`. Owner screenshot confirms new vehicle mesh rendering and disabled native shadow. The previous standard CI [49677845926](https://github.com/henrywork059/AiTL/actions/runs/49677845926) passed; renderer CI [49677845818](https://github.com/henrywork059/AiTL/actions/runs/49677845818) failed. Static review found outdated SVG expectations after source switches/re-entry, corrected here; exact failing job log not inspected.

Removed manual legacy renderer preference/button; automatic compatibility source plane, editing, visible overlays and WebGL failure remain. Retry shown only after failure. Disabled native statuses name the actual startup flags; no auto-enable or auto-install. Preserve legacy backend as authoritative, native isolation, safety and physical-output prohibition. Existing shared vehicle models unchanged. Source transformation guards and release bundle checks performed; actual browser/build/Windows tests not run in connector environment.

## Run and acceptance

1. Ordinary compatible camera uses Three.js with no Legacy view or Three.js preview switch. Editor/overlay compatibility and WebGL fallback remain, with Retry Three.js only for an actual renderer failure.
2. Install optional SUMO runtime if absent (Windows x64 CPython 3.10/3.11), then launch with the flags below. Enable and start the Python simulation before selecting Native SUMO preview; shadow may need time to publish. Standalone evaluation still requires explicit start/play. Confirm A/B/C/D, shadow exit, disabled guidance and 2D diagnostics.
3. Routine owner launches use -SkipTests; use the normal full runner when boot fails or explicitly requested. CI is unchanged; no owner PASS or production authority migration implied.

```powershell
& ".\AI_Traffic_Light\apps\pc-studio\backend\.venv\Scripts\python.exe" -m pip install --require-hashes -r ".\AI_Traffic_Light\apps\pc-studio\backend\requirements-sumo-shadow-win-x64.txt"
```

```powershell
$env:MESH_SUMO_SHADOW='1'; $env:MESH_SUMO_PROJECTION='1'; $env:MESH_SUMO_NATIVE_EVALUATION='1'; & ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipTests
```
