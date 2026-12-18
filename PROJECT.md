# M.E.S.H. Core
Multi-intersection Ecosystem for Smart Harmony (路有靈犀): focused student competition invention for safe intelligent road infrastructure.

## Approved scope
R01.01–06: design progressively; minimum end-to-end system; virtual-first hybrid; one two-way road with one pedestrian crossing; fixed-time first, demand-responsive/adaptive later.
R02.10: connect standalone simulator and M.E.S.H. through observations, decisions and virtual signals.
Defer physical camera AI, hardware, additional intersections and advanced control. Legacy FE00–FE11 retired; reuse only approved compatible assets, not legacy engines or architecture.

## 0_0_1 acceptance
Continuous virtual movement independent of viewer; on-demand 3D scene; direct simulated observations; safe fixed-time cycle; independently validated simulator commands and safe disconnection fallback; focused behavioral tests in the dedicated validation stage. AGENTS.md governs safety, evidence and release acceptance.

## Approved implementation sequence
24 checkpoints; batch by milestone, not individual commits. Establish C01–C03 first, then develop each functional module backend → frontend → integration. Reuse existing Core code. Native NiceGUI routing/components, explicit module registration, shared Python state, memory/JSON configuration and local HTTP/JSON; no speculative infrastructure. Keep the standalone simulator separate. AGENTS.md governs execution and validation.

| ID | Scope |
|---|---|
| C01.01 | NiceGUI entry point, startup/shutdown |
| C01.02 | Page routing and module registration |
| C01.03 | Central configuration, logging and errors |
| C02.01 | Application shell, navigation and workspace |
| C02.02 | Shared theme, typography and reusable controls |
| C02.03 | Status, notifications, dialogs and responsive layout |
| C03.01 | Entity, observation and source formats |
| C03.02 | Signal, decision, command and lease contracts |
| C03.03 | Configuration, status, timestamps and validity |
| C04.01 | Headless world, geometry, movement and scenarios |
| C04.02 | Signal safety, occupancy and communication |
| C04.03 | Simulation page, compatible 3D assets and on-demand rendering |
| C04.04 | Simulation controls and synchronization |
| C05.01 | Observation provider, normalization and summaries |
| C05.02 | Observation interface and live updates |
| C06.01 | Controller lifecycle and fixed-time policy |
| C06.02 | Safe transitions, clearance and conflict prevention |
| C06.03 | Command validation, leases and safe fallback |
| C06.04 | Control interface, status and decision explanations |
| C07.01 | Service and connection management |
| C07.02 | Configuration and health monitoring |
| C07.03 | Settings interface, warnings and recovery |
| C08.01 | Module integration and resource lifecycle |
| C08.02 | Windows launch and PC acceptance preparation |

Deferred: physical camera AI, ESP32, multiple intersections, adaptive/emergency control, historical analytics, SQLite/CSV, advanced 3D effects, user accounts, remote access and dynamic plugins. Preserve mandatory safety restrictions. Checkpoint grouping is not evidence of source completion.
