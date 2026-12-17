# 0_7_0 — Map-centred frontend candidate

Candidate `0_7_0`; previous candidate `0_6_13`; passed baseline `0_6_5`. Owner PASS pending. [VERSION](../VERSION) is the release authority.

## Scope

The owner requested the version change to `0_7_0`. This candidate includes the existing FE00–FE11 frontend implementation and the six-model fleet consolidation from `0_6_13`. The version change adds no traffic-control, hardware or data behavior.

The map-centred frontend provides the three-layer workspace shell, interactive schematic, source-aware junction inspection and Vision, historical analytics, Technology and Evidence, configuration and engineering workspaces, and Presentation View. See [GUI_PLAN §15](GUI_PLAN.md#15-owner-approved-map-centred-frontend-target--17-december-2026-fe00fe11) and [FE analytics contract](FE_ANALYTICS_CONTRACT.md).

## Evidence and acceptance

- The preceding source commit `ae82489cc5edba984a97845c879acf5e43eb1e94` passed [PC Studio CI 49967719206](https://github.com/henrywork059/AiTL/actions/runs/49967719206). That result applies to that commit only.
- Review mandatory CI on the exact `0_7_0` commit. Windows, browser, controlled-hardware and owner acceptance remain pending.
- Physical signal feedback, historical coverage and backup/retention remain unavailable where supporting interfaces are absent. No public-road actuation is authorized.
- The passed baseline remains `0_6_5`. No stable promotion or owner PASS is implied.

## Windows acceptance

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1"
```

Use the [acceptance checklist](TEST_READY_CHECKLIST.md) for the remaining checks.
