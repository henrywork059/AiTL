# 0_7_0 — Map-centred frontend candidate

**M.E.S.H. — Multi-intersection Ecosystem for Smart Harmony (路有靈犀).**
Version `0_7_0`; previous version `0_6_13`; passed baseline `0_6_5`. Owner PASS pending. [VERSION](../VERSION) is the release authority.


## Current frontend

Network opens by default. Use Operation for Network, Analytics, Technology and Evidence, Configuration for Network builder, Devices, Control setup and System settings, and Engineering for Intelligence, Architecture, Research Lab and Diagnostics & Safety. Select a junction to inspect it or open its Vision panel. Presentation View changes display only. The map is schematic and shows the provenance and availability of observations. See [GUI_PLAN §15](GUI_PLAN.md#15-owner-approved-map-centred-frontend-target--17-december-2026-fe00fe11) for implementation status.

## Start here

| Goal | Read |
| --- | --- |
| Project overview | [Brief](PROJECT_BRIEF.md), [function list](PC_STUDIO_FUNCTION_LIST.md), [scope](PROJECT_SCOPE.md) |
| Develop | [AGENTS](../AGENTS.md), [patch playbook](PATCH_PLAYBOOK.md), [roadmap](ROADMAP.md), [developer guide](DEVELOPER_GUIDE.md) |
| Traffic intelligence | [WL01–WL12](WORKING_LOGIC.md), [LC01–LC18](LOGIC_CONFLICT_AUDIT.md), [implementation plan](WORKING_LOGIC_IMPLEMENTATION_PLAN.md) |
| Architecture / interface | [Architecture](ARCHITECTURE.md), [API contracts](API_CONTRACTS.md), [GUI plan](GUI_PLAN.md) |
| Test and diagnose | [Local testing](LOCAL_TESTING.md), [acceptance checklist](TEST_READY_CHECKLIST.md), [debugging](DEBUGGING_AND_LOGGING.md) |
| Release evidence | [Current patch](PATCH_0_7_0.md), [changelog](../CHANGELOG.md), [documentation map](DOCUMENTATION_MAP.md) |

## Run and develop

Use main only for authorized work; other branches require explicit instruction. Leave existing other branches untouched. Verify the actual checkout and clean tracked state; preserve local data. From repository root, use the normal Windows runner:

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1" -SkipTests
```

Expected label: `0_7_0 Candidate`. Enable simulation tools in Camera Sources; the isolated SUMO midblock workspace opens first and defaults to native Three.js. Start evaluation, then Play evaluation; use Return to selected camera for Python with detailed Three.js by default. Native shadow opens in Three.js when enabled and after bounded startup catch-up; see [the SUMO startup patch](PATCH_0_6_11.md) for optional startup flags. No manual legacy view switch; editor/overlay and WebGL fallbacks remain. The production camera/AI source remains unchanged. A candidate on main is not automatically accepted.

## Prior accepted baseline evidence (0_6_5)

- Owner authorized stable promotion on 13 December 2026. Candidate CI [49099683536](https://github.com/henrywork059/AiTL/actions/runs/49099683536) and exact stable-promotion CI [49102695003](https://github.com/henrywork059/AiTL/actions/runs/49102695003) passed. The original promotion-time pending-CI note in VERSION is historical.
- On 14 December 2026 (HKT), owner-supplied Windows runner evidence recorded successful automated checks, frontend build and 22/22 live smoke checks after startup recovery. See [historical patch record](PATCH_0_6_5.md#post-consolidation-owner-windows-validation--14-december-2026-hkt).
- Main-only branch policy commit `1b3c83e71fff71e2bba7767a255f2b7ffe5f8095` passed [CI 49197042982](https://github.com/henrywork059/AiTL/actions/runs/49197042982).

## Current candidate scope

The ordinary compatible simulation camera and native camera shadow now default to Three.js, as does the isolated SUMO workspace. Six vehicle assets (5,716 triangles) are integrated into the shared Three.js vehicle factory. LP-B01 and LP-T01 are retired from active geometry; historical sources are retained. TL-01-R1 vehicle and pedestrian signal heads are now integrated into ordinary Three.js cameras; native signal placement remains pending. Existing generic labels produce six possible appearances (two cars, SUV, two minibus liveries and double-decker); light goods requires an explicit goods/truck label or the all-class browser fixture. Native, WebGL, Windows and performance qualification pending; see [PATCH_0_6_13](PATCH_0_6_13.md).

## Limits

WL01–WL12 and LC01–LC18 are approved/derived design records, not full runtime qualification. Legacy production camera/AI/control authority remains; experimental tracking is opt-in and non-authoritative. Physical queue length remains unavailable. OT accuracy, resource/endurance, full migration, manual UI and hardware qualification remain separate. Preserve research freeze, holdouts and safety interlocks. No public-road signal actuation.

The previous long entry point is preserved verbatim in [START_HERE_HISTORY_0_6_5.md](START_HERE_HISTORY_0_6_5.md); all historical commands there are archival. Keep this page concise and detailed evidence in the existing patch/testing/changelog records.
