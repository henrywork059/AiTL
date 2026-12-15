# M.E.S.H. — Multi-intersection Ecosystem for Smart Harmony (路有靈犀)

M.E.S.H. (legacy repository/code identifier AiTL) is a local/student-scale computer-vision and adaptive traffic-light simulation prototype. It combines a Windows PC Studio application with ESP32-CAM camera nodes, simulation, dataset/training tools, traffic analytics, configurable signal logic, and multi-junction visualization.

The authoritative release state is always in [`VERSION`](VERSION). Current-candidate details belong in `docs/PATCH_<version>.md`; durable architecture and workflow rules belong in the `docs/` guides.

## PC Studio

- FastAPI backend
- React/Vite frontend
- camera receiver and simulation source
- ESP32-CAM profile/session management
- live AI inference with trained YOLO models
- dataset capture, review, labeling and managed training
- occupancy, tracking and traffic-flow analytics
- configurable protected signal timing and adaptive scenario logic
- deterministic simulation experiments
- default Three.js presentation for compatible simulation camera previews with eight shared vehicle assets and articulated pedestrian meshes, bounded visual interpolation and legacy editor/overlay fallback
- Junction Network configuration and visualization
- decision/explainability evidence for simulation/network experiments

One selected source feeds legacy traffic analytics. The shared background worker separately supplies assigned-camera class observations to independent virtual crosswalk controllers. Configured topology does not prove live multi-junction traffic analytics, calibrated fusion or physical signal authority.

## ESP32-CAM

The active production camera path is the V0310-tuned ESP32-CAM implementation. It preserves the `aitl-tcp-jpeg-v1` / `ATL1` framing contract, uses one framebuffer with `CAMERA_GRAB_LATEST`, and retains PC-owned image quality/resolution/FPS settings. Diagnostic firmware remains separate from the production entrypoint.

## Windows workflow

After first-time backend setup, normal update/test/run is one command from any PowerShell directory:

```powershell
& "W:\Code Project\AiTL Ptoject\AiTL\AI_Traffic_Light\scripts\update_test_run.ps1"
```

The runner fast-forwards `origin/main`, protects tracked local work, preserves untracked runtime data, reloads the pulled runner once, runs structure/regression/frontend checks and live smoke, safely replaces only AiTL-owned PC Studio processes on ports 8000/5173, and opens PC Studio.

For faster routine startup with focused checks, add the optional `-ChangedTests` switch:

```powershell
& "W:\Code Project\AiTL Ptoject\AiTL\AI_Traffic_Light\scripts\update_test_run.ps1" -ChangedTests
```

This selects tests for changed code instead of the entire offline suite; shared/unknown changes fall back to full validation. Structure and health checks remain active. Use the default command for comprehensive regression validation.

First-time backend environment setup/recovery:

```powershell
& "W:\Code Project\AiTL Ptoject\AiTL\AI_Traffic_Light\scripts\setup_backend_windows.ps1"
```

## Development and candidate testing

Use `main` only for authorized development and documentation unless the owner explicitly authorizes another branch. Do not create, merge, delete or switch to existing feature branches by default. See [AGENTS.md](AGENTS.md) for the current branch policy. Before updating, verify the checkout is on `main` and tracked changes are clean; preserve local runtime data. Use the normal Windows runner for the selected main revision. A candidate on main is not automatically accepted; follow `VERSION` and its patch record. `-SkipUpdate` is for deliberate validation of an already selected revision and does not establish owner PASS.

## Documentation

Start with:

- `docs/START_HERE.md`
- `docs/DOCUMENTATION_MAP.md`
- `docs/PROJECT_SCOPE.md`
- `docs/ARCHITECTURE.md`
- `docs/PATCH_PLAYBOOK.md`
- `docs/LOCAL_TESTING.md`
- `docs/TEST_READY_CHECKLIST.md`

## Safety boundary

AiTL is a prototype for simulation, model-junction demonstrations and controlled hardware experiments. It does not provide certified or authorized physical/public-road traffic-signal control.

## Optional SUMO viewing and routine launch

Routine owner update/launch may skip tests via `-SkipTests`; use the full runner for startup diagnostics or explicit validation. Native shadow and standalone evaluation are optional, not production authority. If the pinned Windows x64 runtime is absent, install explicitly:

```powershell
& ".\AI_Traffic_Light\apps\pc-studio\backend\.venv\Scripts\python.exe" -m pip install --require-hashes -r ".\AI_Traffic_Light\apps\pc-studio\backend\requirements-sumo-shadow-win-x64.txt"
```

From repository root, enable both native views and launch:

```powershell
$env:MESH_SUMO_SHADOW='1'; $env:MESH_SUMO_PROJECTION='1'; $env:MESH_SUMO_NATIVE_EVALUATION='1'; & ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipTests
```

Start simulation for shadow; start/play explicitly for standalone evaluation. No manual legacy renderer selection; compatibility/editor and WebGL fallbacks remain.
