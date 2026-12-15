# 0_6_6 — HU-01 / TL-01-R1 development candidate

Owner acceptance pending; passed baseline 0_6_5. See [candidate scope](PATCH_0_6_6.md). This development branch is separate from main's eight-vehicle 0_6_6 candidate.

```powershell
git switch feature/interactive-3d-simulation
git pull --ff-only origin feature/interactive-3d-simulation
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipUpdate
```

Verify both WebGL pedestrian views (standing, walking, pause, removal, rotation, camera switching); verify legacy signal aspect changes, mirrored views and fallback. In frontend after dependency installation, run the mesh regression through Vite's bundler (use the locally installed TypeScript compiler/bundler and Node; exact runtime test remains pending). Do not use these instructions to switch or promote main.

---

## Prior baseline evidence (historical)

# 0_6_5 — Owner-accepted stable release

**M.E.S.H. — Multi-intersection Ecosystem for Smart Harmony (路有靈犀)**  
Version: `0_6_5`; previous version: `0_6_4`; passed baseline: `0_6_5`. The canonical [VERSION](../VERSION) and owner acceptance remain unchanged.

## Start here

| Goal | Read |
| --- | --- |
| Understand the prototype | [Project brief](PROJECT_BRIEF.md), [function list](PC_STUDIO_FUNCTION_LIST.md), [scope](PROJECT_SCOPE.md) |
| Develop or repair code | [AGENTS](../AGENTS.md), [patch playbook](PATCH_PLAYBOOK.md), [development entrypoint](DEVELOPMENT_ENTRYPOINT.md), [roadmap](ROADMAP.md) |
| Change a module boundary | [Integration guide](MODULE_INTEGRATION_GUIDE.md), [architecture](ARCHITECTURE.md), [API contracts](API_CONTRACTS.md) |
| Implement approved working logic | [WL01–WL12](WORKING_LOGIC.md), [LC01–LC18](LOGIC_CONFLICT_AUDIT.md), [implementation plan](WORKING_LOGIC_IMPLEMENTATION_PLAN.md), [proposed verification matrix](POLICY_VERIFICATION_MATRIX.md) |
| Run, test or diagnose | [Local testing](LOCAL_TESTING.md), [acceptance checklist](TEST_READY_CHECKLIST.md), [triage](DEVELOPMENT_TRIAGE.md) |
| Review release and research evidence | [Current patch](PATCH_0_6_5.md), [changelog](../CHANGELOG.md), [documentation map](DOCUMENTATION_MAP.md) |

## Run the accepted baseline

From the repository root, verify that local `main` is selected and tracked changes are clean; preserve untracked runtime data. Then execute the normal Windows runner:

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1"
```

It updates `main` by fast-forward and runs the standard checks. Expected label: `0_6_5 Stable`. For the authorized development branch, check the actual remote HEAD and follow [candidate instructions](../README.md); use `-SkipUpdate` only on a deliberately selected clean candidate or already updated checkout.

## Latest verified release and documentation evidence

- Owner authorized stable promotion on 13 December 2026. Accepted candidate CI [49099683536](https://github.com/henrywork059/AiTL/actions/runs/49099683536) and exact promotion CI [49102695003](https://github.com/henrywork059/AiTL/actions/runs/49102695003) passed. The original promotion-time `VERSION` notes mentioning pending CI are superseded by this dated result.
- On 14 December 2026 (HKT), the owner-reported standard Windows run passed 22/22 live smoke checks after targeted startup recovery; see [patch record](PATCH_0_6_5.md#post-consolidation-owner-windows-validation--14-december-2026-hkt).
- Documentation-only audit commit `7ba5139dc7e8f984fc32fdf2638874d0d5c14413` passed [CI 49190977522](https://github.com/henrywork059/AiTL/actions/runs/49190977522). That is evidence at that exact SHA, not a new release or proof that all engineering gates are closed.

## Boundaries

The legacy selected-source controller/analytics path, background multi-camera class observations for virtual crosswalks, optional experimental tracking and isolated simulation experiments are distinct. Tracking remains default-off (`MESH_EXPERIMENTAL_TRACKING=1` opts in); calibration requires revalidation after camera movement or restart. Physical queue length remains unavailable. The approved WL/LC designs are not yet universally implemented or qualified. OT accuracy, target-PC resource/endurance, full simulator migration, manual UI/hardware and physical qualification remain separate gates. Preserve research holdouts, default engines and all safety restrictions. No public-road signal actuation.

## Historical records

The entire previous long START_HERE document is preserved verbatim as [START_HERE_HISTORY_0_6_5.md](START_HERE_HISTORY_0_6_5.md) (snapshot at the pre-split SHA above). Its older commands and pending statements are historical context, not current instructions. For future releases, keep this entry point concise and record detailed dated evidence in the patch, testing/checklist and changelog documents rather than copying all previous versions here.
