# M.E.S.H. — Multi-intersection Ecosystem for Smart Harmony (路有靈犀)

M.E.S.H. (legacy repository and code name: AiTL) is a local/student-scale computer-vision and adaptive traffic-light simulation prototype. It combines a Windows PC Studio application with ESP32-CAM camera nodes, simulation, dataset/training tools, traffic analytics, configurable signal logic, and multi-junction visualization.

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
- opt-in Three.js synthetic road preview with procedural vehicle and articulated pedestrian meshes, bounded visual interpolation and legacy editor/overlay fallback
- Junction Network configuration and visualization
- decision/explainability evidence for simulation/network experiments

Optional tracking is default-off and experimental; calibrated movement/association and conflict advisories do not establish clearance or physical accuracy. Approved future policy is recorded in [WL01–WL12](docs/WORKING_LOGIC.md) and [LC01–LC18](docs/LOGIC_CONFLICT_AUDIT.md), not a statement of implemented behavior.

Exactly one selected physical or simulation source feeds the legacy selected-source capture/traffic path. A separate shared background inference worker also supplies current per-camera class observations to virtual crosswalk controllers. Junction Network topology does not establish simultaneous independent live junction traffic analytics, verified physical fusion or physical signal authority. See [the integration guide](docs/MODULE_INTEGRATION_GUIDE.md).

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

## Testing a separately authorized candidate branch

The normal Windows runner updates `main` and refuses automatic updates from another branch. The former feature branch was deleted during the owner-authorized December 2026 consolidation and subsequently recreated for documentation work; always check the actual remote branch inventory. For a separately authorized future candidate branch, use its actual remote name and a clean tracked working tree. From the repository root:

```powershell
git fetch origin
$candidate = 'feature/interactive-3d-simulation' # example; verify the authorized branch first
git switch $candidate
git pull --ff-only origin $candidate
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Set `$candidate` to the actual authorized branch; create a tracking checkout only if that remote branch exists. Read `VERSION` and its patch record for acceptance checks. `-SkipUpdate` does not constitute owner PASS. For startup recovery, see [the stable release record](docs/PATCH_0_6_5.md#post-consolidation-owner-windows-validation--14-december-2026-hkt).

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
