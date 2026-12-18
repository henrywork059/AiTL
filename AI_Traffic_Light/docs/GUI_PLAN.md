# M.E.S.H. PC Studio — GUI plan and presentation guidance

**Current design authority:** the owner-approved map-centred frontend, 17 December 2026. See the implementation ledger in §15.7 for current progress. This file is the single frontend design and migration plan; it does not own release state or certify implementation.

- [Current design and workspaces (§15.1)](#151-product-and-navigation-contract)
- [Map and live source semantics (§15.2)](#152-map-and-live-source-semantics)
- [Historical analytics (§15.3)](#153-historical-analytics-contract)
- [Migration inventory and workflow preservation (§15.4)](#154-migration-inventory-and-source-evidence)
- [Update sequence FE00–FE11 (§15.5)](#155-update-sequence-fe-package-ids-not-version-numbers)
- [Verification and release discipline (§15.6)](#156-verification-and-release-discipline)
- [Historical UI00–UI06 decisions and validation (§13)](#13-owner-selected-interface-redesign--12-december-2026-u01u02)

The active specification is intentionally placed first while retaining its original §15 number and anchors so the existing roadmap and external references continue to work. Earlier general guidance is consolidated into the new target; dated implementation records remain intact below. The [ROADMAP](ROADMAP.md) owns overall sequencing, [PC_STUDIO_DESIGN_SYSTEM](PC_STUDIO_DESIGN_SYSTEM.md) owns the implemented shared visual system, and [VERSION](../VERSION) owns candidate/baseline status.

## 15. Owner-approved map-centred frontend target — 17 December 2026 (FE00–FE11)

**Status: design approved by owner. Implementation and validation are tracked separately in §15.7.** This section is the canonical new frontend target and supersedes conflicting earlier *future design/layout targets*, not their historical implementation/evidence or existing safety, API, data and release contracts. The approved interactive map-style preview is a design reference, not production code or evidence. Its SVG-style perspective, sample states, links and synthetic numbers must not be shipped as live data. Retain the existing [Carbon & Orange shared design system](PC_STUDIO_DESIGN_SYSTEM.md) and locally hosted Lato as the visual foundation; refine cartographic surfaces without private palettes. The 12–13 December UI00–UI06 implementation is the baseline to migrate, not a competing future frontend. Current capability availability belongs to [PC_STUDIO_FUNCTION_LIST](PC_STUDIO_FUNCTION_LIST.md); candidate state belongs to [VERSION](../VERSION) and [START_HERE](START_HERE.md). Exact dimensions, typography/accessibility adjustments and animation timing are implementation proposals to validate. Do not copy the preview's monolithic HTML/JS; use React/TypeScript, existing Three.js dependency and reusable owners. No new engine, parallel controller, registry or database by default.

### 15.1 Product and navigation contract

One application, three layers, four top-level destinations each. Default launch: Operation / Network. Top bar switches layers; compact context-dependent left rail; central canvas; collapsible right inspector; persistent status/failure information. Use smoothly animated panel and camera transitions without remounting renderers, restarting streams or changing controller state; respect reduced motion, keyboard and touch. Preserve selected junction/camera, map pose, filters, runtime session, and uncommitted draft state (prompt if necessary). Presentation is a global visual mode (larger type, less chrome, full-screen where supported, still shows safety warnings, provenance, freshness and failures), never a control mode or permission escalation. Audience-facing text explains what happened, why, response, underlying technology and benefit; avoid redundant labels such as Cars go/stop. Show actual signal lamps and accessible equivalent movement-specific text on demand. Distinguish capability status (implemented/foundation/simulation-only/planned/out of scope) from evidence class (measured/executed simulation/estimate with assumptions/external literature/proposed/illustrative). English and Traditional Chinese presentation strings; no unsupported competition claims.

| Layer | Primary workspace | Required contextual functions |
| --- | --- | --- |
| Operation | Network | Map, junction detail, pinned/expanded Vision, current decisions, local metrics, feature overlays, significant-event feed |
| Operation | Analytics | Traffic, Efficiency, Intelligence, Reliability; historical filters and drill-down, exports |
| Operation | Technology | Interactive feature gallery, problem/innovation/benefit, status, links to live event, inspector and evidence |
| Operation | Evidence | Verified physical/experiment records, baselines, methods, units, sample size, seeds, uncertainty and limitations |
| Configuration | Network builder | Shared map editor, local geometry, positions, crosswalk assignment, logical topology |
| Configuration | Devices | Saved hardware/camera profiles, source assignment, transport/connection checks and calibration |
| Configuration | Control setup | Regions, protected signal timing and mappings, rules, cooperation relationships |
| Configuration | System settings | Demo profiles, source/presentation preferences, data retention, backup/recovery |
| Engineering | Intelligence | Perception/model inspection, tracking, prediction, decisions, cooperation and actual intermediate evidence |
| Engineering | Architecture | Inspect actual components, inputs/outputs, links and health; explanatory diagrams clearly labeled |
| Engineering | Research Lab | Existing simulation controls, experiments, datasets/capture/review/labels, training/export, model registry, benchmarks and validation |
| Engineering | Diagnostics & Safety | Existing device/camera/service/log inspection, request IDs, freshness, interlocks, fallback/recovery and isolated tests |

Junction/Vision are contextual, not separate primary navigation groups. Read-only Engineering inspection default; explicit development context for mutations, preserve original guards. Configuration draft/validated/applied states, rollback and destructive confirmation. The UI must not turn a visual mode into an actuation permission.

#### Shared visual system and reconciliation of earlier approved elements

Retain the approved shared primitives, semantic colour roles and existing accessible behavior. The approved map-centred information architecture changes the shell and workspace composition; it does not automatically approve new numerical dimensions, fonts, semantic colours or unrelated control changes. Use the implemented design-system reference for the starting layout and §13 for historical decisions. Resolve material conflicting dimensions at FE00/FE01 before implementation; preserve intrinsic hit targets and accessibility floors. Do not re-open settled visual decisions unless the new architecture genuinely requires an exception.

| Earlier design elements (§13) | New frontend disposition |
| --- | --- |
| 01–02: left rail and header | Retain compact icons/labels, accessible toggles and smooth transitions; repurpose header for three-layer selection and presentation, left rail for four destinations per layer. Historical section/page ordering and shell proportions are not a second active target; validate updated sizing and expansion against the approved preview. Preserve Simulation tools access/gating. |
| 03: bottom status | Retain persistent safety, connection, source and failure visibility in every layout, including presentation and collapsed states. Do not add unsupported health/CPU/RAM/model metrics or polling merely for visual completeness. |
| 04: right rail | Consolidate old secondary-page navigation and contextual action groups into the selected workspace's inspector; collapse when unnecessary. Preserve access to existing actions, their original guards and full readable labels. |
| 05–06: workspace and heading | Central map/media/diagram canvas takes priority; consistent responsive spacing, toolbar, accessible title and contained scrolling. Historical panel-only arrangement is not required for the map. |
| 07–11: panel, actions, inputs, tables, status | Reuse shared components, callbacks, disabled/busy/validation/focus states, data semantics, sortable tables, stable IDs and non-colour status cues. |
| 12–14: alerts, dialogs, tooltips | Retain bounded stacking/deduplication, focus restoration, destructive/dirty confirmation and persistent critical alerts. Essential information is never tooltip-only; reduced motion and keyboard/touch access preserved. |
| 15–16: appearance and typography | Preserve Carbon & Orange dark-only palette, licensed local Lato, scalable text, tabular numerals and independent traffic/detection/chart/semantic colours. No silent font substitution; cartographic styling is subordinate to shared tokens. |

Use one reusable primitive per role (toolbar, panel, action/icon button, field, tabs, table/list, status, loading/empty/error, notification, dialog and tooltip). Specialized camera, region, SVG and renderer interactions retain their geometry and owner. No duplicate generic CSS or arbitrary neon/gradient page chrome. Normal text contrast target 4.5:1 and meaningful non-text controls 3:1; verify actual derived states, browser zoom, forced colours, offline font loading and reduced motion.

For every data-dependent view, distinguish loading/refreshing, empty/unconfigured, stale, unavailable, backend/API error and destructive-action result. Keep actual error codes/request IDs visible; fallback content must not hide mutation failures. Critical warnings remain independent of dismissible notifications. Visual navigation, panel expansion and presentation must not cause a source change, save, stream restart, controller reset or renderer remount. Preserve uncommitted drafts and give explicit confirmation before discarding. Presentation mode never grants write access.

### 15.2 Map and live source semantics

- Continuous, map-like spatial canvas, independent local road geometries, not a forced continuous road network or a real geographic basemap. Pan/zoom/rotate/fit, select/focus, accessible node list/search, optional links and overlays (Overview/Intelligence/Perception/Cooperation). Schematic positions are UI coordinates, not GPS or inferred road adjacency. Geographic coordinates optional future scope; no external map dependency required.
- Semantic zoom: far = nodes, source/health and significant events; middle = local road geometry, vehicle and pedestrian signals, observed/simulated road-user representations and active feature; near = local details, decision trace, region overlays and pinned camera access. Keep labels legible and collision-aware; selected junction and critical alerts stay discoverable. No gratuitous camera movement when events arrive. Use viewport culling, bounded render resources and a single shared rendering lifecycle rather than independent WebGL contexts per node.
- Competition prototype: two physical-source junctions, each one road axis and one pedestrian crossing, no perpendicular vehicle road. Lane count/direction and sensor placement are configurable/verify against actual model; two-way road shown in preview is illustrative. Simulated node count and geometry configurable, including more complex intersections; no hard-coded IDs/counts. Reuse approved vehicle/pedestrian/signal/device assets from current accepted implementations when available. Do not conflate crossing registry and advanced junction registry; resolve mapping and identity before UI integration, avoid duplicate nodes, preserve saved config and independent local controllers.
- Physical and virtual sources may be shown together even when not simultaneously available; distinguish connected, observed, commanded, confirmed hardware feedback, estimated, stale, disconnected, manual and simulated state. Do not present controller virtual phase as measured physical signal. Existing global source selection and simulation pause/resume semantics must be preserved until a separately tested additive multi-source design exists. Combined view is not proof of concurrent physical inference, hybrid traffic-flow coupling or cooperative control. No virtual event drives physical output. Real observations never replaced by mock values. Logical link != verified road adjacency, transfer, or message; animate only actual verified exchange and label simulated/illustrative activity. Preserve safe fallback (protected transition, fixed-time where authorised and safe, persistent failure warning; unknown clearance is not clearance).
- Vision uses existing backend relay, selected/assigned source IDs, original-image boxes and canonical region coordinates; no additional browser-to-ESP sessions; no fake camera feed. Pin preview alongside map, expand to raw/detection/tracking/regions. Match frame and observation identity/age; discard late results. Missing positions show region-level occupancy/counts rather than invented tracks. Keep source image, detection labels/boxes, saved region geometry and simulated signal overlay aligned at every aspect ratio, zoom and device pixel ratio. Browser transforms are display-only; preserve canonical source geometry. Compact model/confidence/visibility, capture (where authorized), source/phase/decision and diagnostic controls must not obscure key crossing areas.
- Junction inspector: show source/ID/profile, current evidence, demand, vehicle classes, pedestrian service/clearance, emergency request/verification lifecycle, neighbor context and bounded response/timing when supported. Show actual decision reasons and constraints first, raw values on demand; do not invent an explanation. Group repeated evaluations into significant events. For link configuration distinguish source/destination approaches, enabled state and configured travel-time assumptions from live messages, transfers, predictions and measured traffic. Use generic N-junction topology; no forced A/B pair.
- Signal graphics, phase labels and priority examples are prototype/virtual representations unless independently confirmed and appropriately sourced. Keep measured hardware feedback distinct from a command, an estimate, manual evidence or simulation. No public-road signal authority or bypass of protected transitions.

### 15.3 Historical analytics contract

No whole-junction recording/reconstruction or mandatory continuous video. Extend current analytics/decision evidence owners; audit data availability first. Store structured timestamped events and bounded aggregates, source/session/junction/strategy/provenance, schema version and units. Preserve occupancy (sampled presence), detector class counts (per frame), flow (qualified line/region events), and completed passage semantics separately. A passage is a deduplicated completed crossing/vehicle traversal under a documented direction/region rule, not frame detections or unique persons across the network. Report observation coverage, valid sample count, missing/censored/ambiguous observations; distinguish zero from unavailable. Define start/end of waits, track loss, re-entry and completion; if physical tracking is unqualified, display unavailable or explicitly estimated rather than borrowing simulation ground truth. Weighted aggregates from event counts, not mean of means; median/percentiles from appropriate samples; time bins with explicit timezone/session clock and actual observation duration. Never multiply an example day into real history. Physical/simulation/manual sources separated by default; no misleading combined totals. Provide date/time, junction, source, feature and strategy filters; charts and exported CSV reconcile with raw events and units.

Decision event schema: stable ID, timestamp, source/session/junction, category, triggering evidence/ref, actual reason if provided, requested/accepted/rejected/executed/confirmed outcome (distinct), constraints, source age. Count actual events, not repeated polling or unchanged controller evaluations; group repeats without destroying evidence. Categories: adaptive timing, pedestrian demand/priority, clearance protection, emergency priority, cooperation, prediction, safety restriction, fallback, other; only expose implemented categories with actual data, no invented rationale. Reliability records include failures, availability and recovery, with defined denominators. Preserve existing history/export/clear semantics and explicit confirmation. Set bounded retention/privacy policy; no persistent personal identifiers or unnecessary footage. Research records remain separate from operational analytics.

#### Data display and interpretation

Traffic: completed pedestrian/vehicle passages, classifications, directional flow, demand and queues. Efficiency: wait distributions and trends, crossing duration, vehicle delay and throughput with documented definitions. Intelligence: actual decision types, reasons, execution/outcomes and intervention history. Reliability: faults, safety restrictions, fallback duration, availability and recovery. Keep sampled occupancy and track-derived flow as separately labelled views; never sum sampled presence into throughput. Support meaningful filters, bounded tables and export with time interval, units, sample count and observation coverage. Missing values remain unavailable, not zeros. Compare network metrics only where the underlying observation and source contracts are comparable.

### 15.4 Migration inventory and source evidence

Planning snapshot: main 76882e7b10200d19b92aaf8c4ed11565d2fdf0c2, VERSION 0_6_13 candidate owner PASS pending; passed_baseline 0_6_5. Existing exact source CI runs 49685726180 and 49685726291 succeeded, not Windows/hardware PASS. Feature branch is divergent and must be left untouched under current owner main-only policy; no merge or branch creation. Recheck actual HEAD/version/CI before execution.

Inspected App.tsx, AppShell.tsx, appNavigation.ts, JunctionNetworkPage.tsx (initial sections), frontend package.json, AGENTS and function catalog: App owns activePage (dashboard default), global source/refresh state; current six navigation sections; JunctionNetworkPage loads typed overview and crosswalk data and owns config draft; React/Vite/Three.js 0.187.0 available. Legacy analytics selected-source-only; background shared worker provides assigned-camera preview/class observations and virtual crosswalk controllers; no proven independent physical wait/flow/cooperation from these facts. Existing frontend mock fallback must never populate new live analytics/maps without explicit illustrative designation. Full current baseline screenshot/API/test inventory remains FE00, not completed by this planning read.

| Existing owner/page IDs | New access path (reuse existing behavior, not rewrite) |
| --- | --- |
| dashboard; logs | Network system status; Diagnostics & Safety |
| junction_network; crosswalks | Network and Network builder; preserve current crossing-first monitoring/advanced junction tools |
| camera_settings; camera_sources (legacy) | Devices; retain compatibility access, global source behavior |
| camera_diagnostics | Diagnostics & Safety / Devices connection checks |
| live_ai | Network Vision; Engineering Intelligence read-only |
| zone_editor (legacy); CrosswalkRegionEditor | Control setup; compatibility and polygon/side-coordinate semantics |
| signal_timing; live_signal_adjustments; traffic_logic | Control setup; Network decision explanation and Engineering inspection; preserve manual-test provenance and guards |
| traffic_analytics | Analytics; preserve existing occupancy/flow/filter/export/clear behaviors |
| simulation_lab; NativeSimulationWorkspace; FakeJunctionDemoPage | Research Lab and authorized demonstration shortcuts, preserve simulation-tool visibility and isolation |
| dataset_capture; dataset_review; train_export; model_registry | Research Lab development tools; read-only model inspection in Intelligence |

#### Preserve working workflow details during migration

- Signal Control: retain Live Decision, Signal Timing, Scenario Rules, Test & Safety and History workflows as contextual tools in Control setup and read-only inspection where appropriate. Keep scenario list plus selected editor (rather than one unbounded form), rank, trigger, response, target phases, persistence/cooldown, eligibility/winner reasoning, manual test provenance, timing bounds, safety validation and history actions. UI must use existing authoritative callbacks.
- Research Lab: retain run controls, stored-run selector, Summary / Waiting & queues / Throughput / Signal behavior / Raw samples views, mode/sample selection, raw-data pagination/scrolling, run lifecycle and exports. Compare fixed/adaptive/cooperative strategies using comparable scenarios, explicit units, metric direction, seeds and configuration snapshots. Executed simulation is not field evidence.
- Dataset and model tools: preserve capture identity and source metadata, annotation/label editing and dirty state, dataset construction, model registry load/unload/default/delete/upload, training/export lifecycle and explicit destructive confirmations. Do not conflate raw captures, labels, managed datasets, runs and model registry state. Do not remove or replace working advanced workflows with static Technology descriptions.
- Device/region tools: preserve saved connection profiles, source selection, calibration, paired crosswalk sides, region editor transforms/undo/save, source switching/retirement, and actual transport diagnostics. Configuration draft updates must not be overwritten by live polling.
- Reuse overview/list-detail, spatial editor, rules editor, registry, visual inspection/capture and experiment/analysis templates from the earlier UI unification (§14.2). Keep current IDs and compatibility access, while the new twelve-workspace navigation deliberately replaces historical ordering. Maintain simulation gating. For each existing action track inventoried/migrated/tested/owner accepted independently; log justified exceptions and screenshot/regression evidence.

Reuse App.tsx composition, layout/AppShell.tsx, constants/appNavigation.ts, types/app, shared styles/tokens, AppStatusBar and overlays. Reuse junctionNetworkApi/view/types, intersection_network.py, junction_network_overview.py, crosswalk config, camera_frames.py, remote_camera_manager.py, signal_rules.py, decision_context.py, decision_evidence.py, existing analytics and experiment owners. Keep typed lib/*Api.ts, apiClient.ts envelopes/errors/request IDs, useSerialPolling and source-generation guards. Reuse existing renderer/meshes after inspecting actual current source owners; avoid duplicating physics, transport or timing. Any additive schema/endpoint change requires API_CONTRACTS/DATA_FORMAT/error docs and deterministic tests; backward-compatible saved data and migration rollback, no destructive cleanup. Protect capture, dataset, labels, model weights, config, logs and output data from commits/overwrite.

### 15.5 Update sequence (FE package IDs, not version numbers)

The package scopes and gates below remain in force. See §15.7 for implementation status. No reservation of versions or change to the existing 39-objective accounting. Roadmap P4/U01/U02 follow-on; preserve other numbered dependencies and gates, CI/research freeze and reserved holdouts. FE00 baseline is a prerequisite; FE01 then FE02–04; FE05 can progress independently after source/metric audit; FE06 uses real available evidence, FE07 shares map; FE08–09 reuse existing tools; FE10–11 after core workflows. Each package separately reversible, scope-limited and independently tested. Do not remove working pages before equivalent access and parity evidence.

| ID | Scope and deliverable | Acceptance gate |
| --- | --- | --- |
| FE00 | Audit current navigation, API/source contracts, renderer/geometry, persistence, historical events and every existing action; capture rendered baseline and parity checklist, plan owner boundaries | All 18 current IDs plus nested/legacy routes accounted; actual baseline CI/Windows/browser evidence and gaps recorded; no runtime behavior change |
| FE01 | Shared three-layer shell, 12 destinations, context store and preserved compatibility routes; accessible chrome and global presentation foundation | Default Network route safe; all old actions reachable; layer/selection/drafts and polling stable; no duplicate controller or streams; persistent warnings |
| FE02 | Reusable real 3D schematic map component, plan/tilted perspectives, pan/zoom/rotate/focus/fit, logical links and semantic detail; independent geometry | Two single-axis physical placeholders and configurable virtual nodes; no forced road adjacency; deterministic selection/layout, disposal, keyboard and responsive tests; no source claims |
| FE03 | Bind map to actual overview/renderer/source contracts and state provenance, live traffic/pedestrian lamps and feature feed | No stale/wrong-source substitution; actual/commanded/unknown distinguished; link/decision overlays grounded; source disconnect/reconnect tests; no physical actuation |
| FE04 | Contextual junction detail and Vision, camera pin/expand, raw/AI/tracking/region toggles, local details and analytics links | Correct camera identity, freshness, canonical geometry, no duplicated relay/polling; rapid switching and unavailable states tested |
| FE05 | Historical metric/event schema audit, additive persistence/aggregation if needed, Analytics charts/filters/decision drilldown/exports | Deterministic passage, wait, censoring, dedup, timezone, zero/unavailable and weighted aggregate tests; source separation and chart/table/CSV parity; no invented historical data |
| FE06 | Technology gallery and Evidence workspace connected to actual feature status, inspectors and available study records | Every feature tagged and traceable; unavailable/proposed cases honest; methods, baseline, seeds, uncertainty/limitations; no new research implied |
| FE07 | Shared map Network builder and guided create/connect/map/configure/validate/apply workflow; Devices, Control setup, Settings | Existing config roundtrip, draft preservation, validation/rollback and edit guards; source geometry and control parity; no live/public-road output |
| FE08 | Intelligence inspector with actual perception, tracking, predictions, decision/evidence and cooperation traces | Read-only default, actual trace vs explanatory diagram distinct; unavailable candidate reasoning remains unavailable; stale/wrong-source and safety rejection tests |
| FE09 | Architecture, Research Lab and Diagnostics & Safety; preserve capture/annotation/training/models, experiments, logs and diagnostic tools | All current action parity, training/run lifecycle and exports; architecture derived from code; interlocks/fallback visible; isolated tests only |
| FE10 | Global presentation mode, larger type, EN/Traditional Chinese, guided physical–virtual demo flow, useful shortcuts and failure states | Full-screen/exit, no hidden safety warning, no control mutation on view change; audiences see source, feature, decision, evidence; no automatic scenario claims |
| FE11 | Complete regression, browser/Windows acceptance, resource and lifecycle profiling, rollback and documentation reconciliation | Exact candidate CI, frontend tests/typecheck/build, offline/seeded/smoke, local UI and authorised physical bench acceptance separately; owner PASS required; no automatic promotion |

### 15.6 Verification and release discipline

For each authorized code patch: inspect actual branch/HEAD/VERSION/CI, smallest relevant owners/tests, preserve API/error/status/requests, targeted deterministic regressions, then npm run test:data-access, typecheck/build as applicable, affected backend/structure/seeded/CI checks. Compare actual browser screenshots at 1440×1000, 1920×1080 and 600×900/420px fallback, keyboard/focus, zoom, long names, reduced motion, no stream, stale/unknown, failure/fallback, empty data, unsaved drafts. Verify render disposal, stable frame cadence, memory/CPU/GPU versus FE00 baseline on target PC with one and multiple junctions (proposed stress 10/50 with semantic zoom; resource budgets to agree from measurements, not claim performance). Test source-switch races, camera errors, data integrity, presentation mode and safety non-mutation. No synthetic results represented as real. All 12 workspaces reachable, old action parity checklist complete or documented owner-approved exception. No premature removal of old UI: preserve compatible rollback path until integration passes; revert focused commits/config migration only, never force-push or erase runtime data.

Normal owner test remains scripts/update_test_run.ps1 from project root; record actual commands/exit codes, exact SHA, screenshots, limitations and pending hardware acceptance. Every separately authorized next candidate increments Z by one under project rules, no version reservation here; maintain release bundle and passed_baseline, never promote without explicit owner PASS. The 17 December planning and consolidation commits are documentation only; no new runtime, experiment execution, firmware, physical signal actuation, branch changes, or acceptance. Public-road signal control remains out of scope.

### 15.7 Implementation ledger

The [frontend completeness audit](FRONTEND_COMPLETENESS_AUDIT.md) reviews the source at `defca5f47fb446b271d3fd548f8866aa4d0098e3`. Candidate `0_7_0` has substantial implemented paths, with mandatory gaps in every package. The source assessment below supersedes the earlier package-level implementation claims. Runtime correctness, CI qualification, Windows, browser, hardware and owner acceptance remain separate and pending. The passed baseline remains `0_6_5`.

| Package | Source status | Complete requirements |
| --- | --- | ---: |
| FE00 · Baseline and migration inventory | PARTIAL | 4/8 |
| FE01 · Three-layer application shell | PARTIAL | 6/17 |
| FE02 · Interactive 3D network map | PARTIAL | 8/20 |
| FE03 · Live junction integration | PARTIAL | 2/14 |
| FE04 · Junction and Vision inspection | PARTIAL | 4/13 |
| FE05 · Historical traffic analytics | PARTIAL | 6/20 |
| FE06 · Technology and Evidence | PARTIAL | 4/11 |
| FE07 · Configuration workspaces | PARTIAL | 9/20 |
| FE08 · Engineering intelligence | PARTIAL | 3/12 |
| FE09 · Engineering tools, diagnostics and safety | PARTIAL | 8/18 |
| FE10 · Competition presentation | PARTIAL | 3/11 |
| FE11 · Integration and documentation | PARTIAL | 3/12 |

The audit contains the requirement-level evidence, existing-action preservation map and prioritized corrective work. In particular, source classification, stale and fallback displays, decision attribution, contextual navigation and unavailable supporting interfaces need attention. No runtime change or promotion is authorized by this record.

## Historical redesign and implementation records (12–13 December 2026)

Sections 13–14 are retained as the dated approved decisions, planning records and software-validation history of UI00–UI06. Their old shell dimensions, six-group navigation, branch instructions, candidate/baseline statements and provisional approvals describe those checkpoints, not current execution instructions. In particular, the pending-acceptance language at the local implementation checkpoint predates the documented owner acceptance of stable 0_6_5. Use §15 for the new target, [AGENTS](../AGENTS.md) for branch/authorization rules and [VERSION](../VERSION) for current release state. This consolidation does not retroactively change historical records or reopen completed UI00–UI06.

## 13. Owner-selected interface redesign — 12 December 2026 (U01/U02)

**Status: design elements 01–16 approved 12 December 2026; UI00–UI06 implemented and locally software-validated 12–13 December 2026, consolidated through PR #15 and included in owner-accepted stable 0_6_5. See [PATCH_0_6_5](PATCH_0_6_5.md) for evidence and remaining gates.** This section specifies the Carbon & Orange redesign. It supersedes conflicting earlier visual *targets* in this document during `UI01–UI06` implementation while preserving existing functionality, API contracts, camera/region coordinates, safety boundaries, and release gates. See [ROADMAP](ROADMAP.md) for sequencing and [PC_STUDIO_DESIGN_SYSTEM](PC_STUDIO_DESIGN_SYSTEM.md) for the reconciled Carbon & Orange implementation reference; [UI_REDESIGN_VALIDATION](UI_REDESIGN_VALIDATION.md) records exact local commands, commits, screenshots and limitations.

### 13.1 Design decision register

| ID | Element | Owner-approved specification |
| --- | --- | --- |
| 01 | Primary navigation (left) | Icons-only collapsed at 5% of window width; expand to 16% on hover as an overlay, no workspace resize; auto-collapse on pointer leave, stable icon positions; keyboard/touch alternatives. |
| 02 | Application header (top) | Hover-expandable branding/workspace context/utilities; collapsed 0.5% and expanded 6% of window height; push workspace downward; keyboard/touch alternatives. |
| 03 | System status bar (bottom) | Hover-expandable, expanded 3.5% of window height; API connection, source mode, device status, safety status, version, AI model status, error count, system resource usage. Critical warnings remain visible even when collapsed. Overlay expansion approved by owner on 13 December 2026: preserve workspace dimensions, do not resize/remount visual workspaces, and prevent occlusion of critical controls/warnings. Collapsed height 1.0% of window height with a neutral strip and expansion handle approved by owner on 13 December 2026. Provide accessible pointer, keyboard and touch activation targets independently of the thin visual strip; maintain persistent critical warnings in both states. |
| 04 | Secondary navigation (right) | Collapsed 5% of window width; hover expands intrinsically to fit content, no fixed minimum beyond collapsed width, preferred maximum 30% (may exceed when necessary); internal spacing 10% of resolved expanded navigation width, clamped to 4–12 CSS px (owner approved 13 December 2026); pill buttons; overlay, no workspace resizing; full SVG icons and complete labels on one line, no truncation, ellipses or wrapping; keyboard/touch alternatives. Hybrid purpose approved by owner 13 December 2026: page navigation within the active existing section and contextual tools for the active page, presented as distinct groups. |
| 05 | Main workspace | Separate panels; outer margin 2%, panel spacing 1.5%, corner radius 1.5%; owner approved 13 December 2026: calculate all three from the shorter dimension of the available workspace, before applying workspace margins; clamp margin to 8–32 CSS px, spacing to 6–24 CSS px and radius to 4–16 CSS px. Use the same scalar on both axes; overlay expansion must not change the workspace basis. Preserve responsive layout, accessible content, source aspect ratio and coordinate integrity. |
| 06 | Page title and toolbar | Inline title area, preferred height 5% of available workspace height (unified control sizing below), centred title, no description or breadcrumb; labelled SVG action buttons; intrinsic responsive sizing. |
| 07 | Panel headers | Divider style, centred title, preferred height 6% of panel height (unified control sizing below), labelled action buttons and title SVG icon; collapsible where appropriate; essential safety information remains visible. |
| 08 | General action buttons | Pill shape; filled primary and outlined secondary actions; preferred height 5% of available workspace height, internal padding 10% of resolved control height (unified control sizing below), left SVG icon, centred content; intrinsic width, full single-line labels, accessible interaction states. |
| 09 | Inputs and selection controls | Outlined pill fields, labels above, preferred height 5% of available workspace height, internal padding 10% of resolved control height (unified control sizing below), boolean toggle switch; readable values, validation states, intrinsic sizing, keyboard access. |
| 10 | Data tables/lists | Alternating row colours, preferred row height 5% of available workspace height (unified control sizing below), left-aligned cells, filled selected row, sticky headers, sortable columns; preserve current table functionality, complete values, keyboard navigation and appropriate scrolling. |
| 11 | Status indicators | SVG icon and complete label, status-tinted pill background, text 90% of body; semantic states, accessible contrast and persistent critical warnings. |
| 12 | Notifications/alerts | Bottom-right, tinted surface, preferred width 35% of viewport width, preferred limits 280–480 CSS px (owner approved 13 December 2026), minimum 16 CSS px viewport clearance on each side, with content-adaptive sizing and accessibility overrides; success/informational dismissal 10 s with countdown bar; oldest nearest the selected edge; warnings/errors persist until dismissed, critical alerts until resolved; suppress duplicates, accessible responsive sizing. |
| 13 | Modal dialogs | Centred floating container, preferred width 55% of viewport width with preferred limits 360–960 CSS px; corner radius 3.5% of resolved modal width limited to 8–24 CSS px; minimum 16 CSS px viewport clearance on each side, with content-adaptive sizing and accessibility overrides (owner approved 13 December 2026); background dimming 55%, centred title and footer actions, close icon; outside-click dismissal for eligible dialogs; content-adaptive height, internal scroll, keyboard/focus management, explicit destructive confirmation, unsaved-change protection, persistent critical warnings. |
| 14 | Tooltips | High-contrast rounded surface, automatic placement, 1500 ms pointer-hover delay, text 90% of body, directional arrow and contextual explanation; content-adaptive, collision avoidance, overlay, keyboard/touch alternatives; essential information never tooltip-only. Original comment "M" retained verbatim, not interpreted as a requirement. |
| 15 | Colour palette | Carbon & Orange, dark-only/default. Workspace #191919; navigation #232323; panels #2D2D2D; primary accent #FFAB63; primary text #F4F4F4; secondary text #B5B5B5. Preserve independent semantic safety colours and non-colour status distinctions. |

### 13.2 Typography (element 16; owner approved 13 December 2026)

Owner-approved: Lato; base body 14 px equivalent in scalable rem; page title 150% (21 px equivalent), weight 600; panel title 120% (16.8 px equivalent), weight 500; body weight 400; line height 1.3; status and tooltip text 90% (12.6 px equivalent); tabular numerals where supported. Verify actual bundled Lato weights (400/500/600), licensing, offline font loading, font fallback, zoom and tabular-number features during implementation. Do not silently synthesize unavailable weights or substitute a different approved font; document any availability limitation and obtain owner approval for a material substitute. Do not embed font files from the conversation or infer actual font loading from fallback SVG rendering.

### 13.3 Implementation interpretation and constraints

- Relative layout sizing, not a fixed-pixel shell. Specify denominator for every relative measurement before coding: viewport dimensions for 01–04 shell dimensions; element 04 internal spacing uses clamp(4px, 10% of resolved expanded navigation width, 12px). Resolve intrinsic width and spacing without feedback oscillation or label clipping; validate stable width on repeated expansion, narrow fallback and zoom. Element 05 uses the shorter available workspace dimension before margins (margin 2% clamped 8–32 CSS px, gap 1.5% clamped 6–24 CSS px, radius 1.5% clamped 4–16 CSS px); elements 06–10 use owner-approved unified sizing (13 December 2026): page toolbar, buttons, inputs and table rows target 5% of available workspace height; panel headers target 6% of panel height; all use preferred limits 40–56 CSS px, allowing larger intrinsic dimensions for content or accessibility. Where previously approved (08–09), internal padding is 10% of resolved control height. Use a stable workspace measurement independent of overlay expansion; avoid cyclic sizing for auto-height panels by using a stable allocated panel height where available and intrinsic sizing otherwise. These are preferred dimensions, not fixed clipping limits. Elements 12–13 use owner-approved responsive overlay sizing (13 December 2026): notification width clamp(280px, 35% of viewport width, 480px); modal width clamp(360px, 55% of viewport width, 960px); modal radius clamp(8px, 3.5% of resolved modal width, 24px). Preserve at least 16 CSS px clearance from each viewport side; available space and accessibility take precedence over preferred width limits, with intrinsic content adaptation and internal scrolling where needed. Preserve approved notification lifetimes, stacking, modal dimming and dismissal/safety semantics. All recorded global sizing denominators are now approved; implementation-specific measurement, responsive fallback and accessibility details must be validated, not treated as additional owner approvals. Use intrinsic minimums, scalable typography, accessible pointer/focus targets and responsive reflow rather than inaccessible fractional slivers. Preserve camera aspect ratio and canonical image/region coordinates at every viewport, zoom and device pixel ratio.
- Use existing `AppShell.tsx`, `App.tsx`, `constants/appNavigation.ts`, shared styles/tokens/components and typed API layer. Group navigation using existing APP_SECTIONS/visibleSections; the left rail selects the existing section, the right rail presents its existing pages and a separate group of contextual actions supported by the active page. Keep existing page IDs, ordering, simulation gating and compatibility access; preserve existing per-page actions and their authoritative callbacks, disabled/busy states, confirmation and safety checks. Do not invent actions from illustrative previews or move safety-critical controls solely into a collapsible overlay; avoid duplicated business state or polling. Exact contextual action membership is subject to the page inventory and parity review; retain page IDs, order unless separately approved, hidden simulation-tool gating, legacy access/compatibility, current source identity and active-page semantics. Header utilities must retain Simulation tools access. Do not duplicate page/service state or remount stateful camera/native simulation owners on shell expansion or unrelated style changes. For narrow/touch use explicit accessible toggles/pickers; expanded overlays must be dismissible and not obscure critical alerts. If complete labels cannot fit in viewport, use accessible full-width/scrollable fallback without clipping or altering workspace geometry.
- Status data: reuse authoritative existing sources only. Report unsupported CPU/RAM/device/model/error metrics as Unknown/Unavailable, not zero or healthy. Distinguish connected transport from fresh frames, receiver from simulation/manual sources, current vs stale snapshots, simulated signal permission from physical authority. Preserve request IDs/error details/logs. No additional polling loops; any future telemetry contracts require separate approval. Tinted status colours separate from orange interaction accent and traffic-signal visualization palette. Contrast target 4.5:1 normal text and 3:1 meaningful non-text controls; verify all derived colours, focus, disabled, selected, hover and error states.
- No global CSS change may invalidate camera/region geometry, pointer transforms, native/legacy workspace ownership, keyboard/drag interactions, safety controls, current dataset/training workflows, or chart semantics. Avoid new dependencies unless justified; self-host fonts only after license review. Preserve saved data, API shapes, error contracts, logging, source provenance, existing simulation default, S04 migration gates, research freeze/reserved holdouts, all mandatory CI and physical-output restrictions. Existing light/system runtime remains until the approved dark-only target is implemented; migrate appearance preferences safely without changing unrelated persisted settings.
- Notification timers pause appropriately on focus/hover; errors retain context, critical warnings cannot disappear through dismissing an ordinary toast or modal. Accessible live announcements must avoid repeated flooding. Modal focus trap/restoration, Escape/outside-click only when safe, unsaved-change handling and explicit destructive confirmation. Tooltips must remain keyboard/touch accessible; no exclusive safety information.
- Page arrangements and illustrative status values in design previews are NOT approved page layouts, live telemetry, measured results or new functionality. Individual page design/functional review is required before page-level changes. No cross-intersection tracking, new perception capability, real signal actuation or release gate activation is authorized.

### 13.4 Bounded implementation packages (under existing U01/U02, P4)

Owner authorized UI00–UI06 execution on 13 December 2026. The seven packages were implemented as sequential reversible local changes and locally software-validated on `feature/interactive-3d-simulation` during 12–13 December 2026; exact commits, commands, responsive screenshots, regressions and limitations are recorded in §13.5 and [UI_REDESIGN_VALIDATION](UI_REDESIGN_VALIDATION.md). This is software implementation evidence, not owner acceptance of candidate `0_6_5`, Windows/ESP hardware acceptance, field qualification or release promotion. Preserve `VERSION` candidate status and `passed_baseline` `0_6_4` until separate owner authorization.

| Package | Dependencies | Scope | Focused acceptance | Status |
| --- | --- | --- | --- | --- |
| UI00 | None | Inventory current shell, page owners, CSS, components, actual data sources, existing browser/regression tests; complete all-page action/state and CSS inventory with baseline browser screenshots; map pages to §14.2 templates, approved elements and test cases; verify font availability, authoritative status sources, accessible activation and responsive feasibility; record material exceptions, migration and rollback. | All existing normal and legacy routes accounted for; complete traceability of 01–16, baseline screenshots, action/state parity checklist, test mapping and unresolved material exceptions; no runtime changes. | COMPLETE (local) |
| UI01 | UI00 | Shared dark palette tokens, semantic roles, locally bundled approved typography; preserve visualization colours and data. | Contrast and actual font loading/weights verified offline; zoom and persisted preference compatibility; no coordinate/functional regression. | COMPLETE (local software; see evidence) |
| UI02 | UI01 | Four-edge shell (01–04), main workspace (05), page title (06); reuse navigation constants and existing context sources. | 5%/16% left overlay, 0.5%/6% top push, content-fit 5% right hybrid overlay (distinct page and contextual-action groups, correct active-page state, existing action parity, 10% expanded-width spacing clamped 4–12 CSS px, stable intrinsic sizing), status 1.0% collapsed with expansion handle and 3.5% expanded as overlay without workspace resizing, independent accessible activation and persistent critical warnings; verify element 05 shorter-dimension margin/gap/radius calculations and approved clamps at desktop, ultrawide and narrow sizes; verify element 06 toolbar sizing and intrinsic overflow handling; verify no unintended central resize, icon/label clipping, focus loss, inaccessible activation, source remount, stale status, or critical warning occlusion. | COMPLETE (local software; see evidence) |
| UI03 | UI01–02 | Shared panel headers (07), action buttons (08), inputs (09), tables (10), status indicators (11). | Verify approved 5% workspace / 6% panel height sizing, 40–56 CSS px preferred limits and 10% control-height padding where approved; intrinsic growth, stable layout, keyboard/focus/validation/sort/selection/collapse regressions; full labels and readable values, stable row identity, preserved existing callbacks and all saved data. | COMPLETE (local software; see evidence) |
| UI04 | UI03 | Notifications (12), dialogs (13), tooltips (14), shared accessible overlay/focus management. | Verify approved overlay width/radius calculations and 16 CSS px viewport clearance, narrow/zoomed layouts and intrinsic content fit; real-clock timer/stack/dedupe tests, critical-alert persistence, modal focus restoration and destructive/dirty form protection, 1500 ms hover delay and viewport collision cases; no layout shift. | COMPLETE (local software; see evidence) |
| UI05 | UI02–04 | Individual page-by-page adoption: Dashboard/Logs; Cameras/Diagnostics; Crosswalks/Network/Default Timing/Live Adjustments/Signal Control; AI Models/AI Preview/Capture/Review/Training; Simulation Experiments and Traffic Analytics. Retain legacy pages. | Apply approved shared styling without repeated owner approvals; separate owner approval only for material workflow/layout changes; regression per page group, before/after evidence and documented exceptions; existing API/status/coordinate/capture/training/experiment contracts preserved; no new capability or engine migration. | COMPLETE (local software; see evidence) |
| UI06 | UI05 | Integrated validation, evidence, documentation reconciliation and owner Windows acceptance. | Full mandatory offline/seeded-network producer+verifier, typecheck/build, standard and applicable native/Windows browser CI on exact candidate SHA; actual screenshot inspection and keyboard/zoom/touch/responsive checks; limitations recorded; explicit owner PASS separate from CI. | COMPLETE (local software; see evidence) |

### 13.5 Verification and release gate

Use existing real-clock browser harnesses and deterministic fixtures, with actual screenshot artifacts at desktop 1440×1000 and narrow 600×900 (also 420 px narrow canvas where applicable), additional zoom/touch/keyboard cases and meaningful state transitions. Retain evidence of actual executed assertions and screenshots, including failures; do not claim synthetic UI fixtures as hardware tests. Validate navigation IDs and visibility, overlay vs push dimensions, camera transform round trips, source/lease/generation ownership, protected signal states, destructive actions, accessible focus, stale/error display, and no new polling or unsupported metrics. Inspect browser console/network errors and regressions in existing screenshot workflows. Use standard project acceptance runner and preserve all mandatory gates.

The original specification commit was planning-only. UI01–UI06 now have separate reversible local implementation/evidence commits; see [validation](UI_REDESIGN_VALIDATION.md). All 16 navigable pages have genuine 1440×1000, 600×900 and 420×900 live-backend screenshots; all shell edges and real cancelled confirmations have additional evidence. The complete Windows runner, 163 offline regressions plus preflight, seeded producer/verifier, frontend checks and actual browser workflow suite passed locally. Physical camera/model/SUMO field qualification and owner PASS remain separate. No new candidate, version change, push, main merge, physical actuation, CI05B or release-gate activation occurred. Future candidate/version changes require separate authorization and the atomic release bundle rules.

### 13.6 Implemented ownership and rollback traceability

Elements 01–06: existing AppShell/AppStatusBar/appNavigation and layout styles. Elements 07–11: shared base/components styles, Icon and DataTable, with existing page data/callback owners. Elements 12–14: one Overlays owner, awaited confirmation migration, TooltipLayer and page-owned notification context. Elements 15–16: tokens/base styles and licensed public/fonts/lato assets. Detailed page-group ownership, package commits, tested navigation/source/coordinate invariants, actual screenshots and remaining qualification boundaries are recorded in [design system](PC_STUDIO_DESIGN_SYSTEM.md) and [validation](UI_REDESIGN_VALIDATION.md).

Rollback is package-based in reverse dependency order; runtime datasets/configuration/models/builds remain outside source commits. No parallel camera/controller state, backend contract, polling loop or source/region coordinate system was introduced. Existing native/legacy owner retention and hidden compatibility IDs are preserved. Numbered roadmap delivery and accepted release metadata are unchanged.

## 14. Unified current-UI migration — 13 December 2026

**Status: planning revision, not implementation or acceptance.** Owner direction: unify the current UI; use interactive owner decisions only where needed. Retain approved elements 01–16, including typography settings approved 13 December 2026. This section refines UI00–UI06 without creating a separate roadmap, reserving versions, or approving unresolved settings.

### 14.1 Source audit and gaps

Inspection at feature HEAD `0c40c30b454a15f8d6020d79436045843fbb45d0`, VERSION/passed_baseline 0_6_4. Main was two commits ahead at `6105e8f13222ba377619923058e696d0ca7494f9` with no files changed in the comparison; push CI 48949549252 at the inspected feature HEAD reported success. This is a source-level partial audit, not a rendered/browser or complete component inventory. Do not infer that newer local Codex changes have been pushed.

- `src/styles.css` imports tokens/base/layout/components; reuse these owners. At the historical pre-redesign checkpoint, `tokens.css` had system-adaptive light/dark slate/mint, Segoe UI, 252px sidebar, 40px control minimum and 4px spacing ramp. Preserve independent chart/scene and semantic roles.
- `src/layout/AppShell.tsx` (correct path) currently renders a labelled left sidebar, brand/simulation toggle, native mobile picker, title/description/context header; `components/AppStatusBar.tsx` separately displays version/API/detection count/physical-authority boundary. Consolidate repeated context rather than duplicate new polling or lose warning text.
- `constants/appNavigation.ts` owns six existing section groups, 16 normal page IDs (simulation gated), and two legacy page IDs. Reuse the authoritative order, visibility and IDs.
- Dashboard, Crosswalks, Live AI and Simulation Lab use a mixture of shared panel/header/form classes and page-specific layout/CSS. Live AI repeats its page title in a panel; experiment workspace has its own header, tabs, controls and table classes. Treat these as migration candidates; retain meaningful panel labels and specialized functional layout. Inventory remaining pages, stateful overlays and actual browser behavior before claiming all inconsistencies found.

### 14.2 One UI system, multiple workflow templates

Use the existing shared CSS role/token architecture and reusable React components where useful; do not replace the stack or introduce a second parallel design system. Keep page modules responsible for business/state/API behavior. Introduce or extend a single reusable primitive per role: page toolbar, panel/header, action/icon button, field/select/toggle, tab strip, data table/list, status, empty/loading/error display, notification, dialog and tooltip. Prefer native accessible elements and the existing components where suitable. Centralize SVG icon definitions and sizing (not emoji or font glyphs); consistent action verbs, selection, disabled/busy, keyboard focus, validation, scroll and destructive confirmation. No page-specific chrome colours, duplicate generic control rules, or ad-hoc header styles unless a documented necessary exception. Avoid replacing specialized camera/SVG/canvas interaction controls merely for appearance. Distinguish UI chrome from traffic/detection/graph geometry and chart semantics.

| Existing workflow | Proposed shared template | Preserve |
| --- | --- | --- |
| Dashboard, System Logs | Overview / searchable data list | health, actual diagnostics, request IDs |
| Camera Settings, Diagnostics | List/detail + visual preview | source identity, connections, preview aspect ratio and lifecycle |
| Crosswalks, Network | List/detail + spatial editor | edge geometry, region transforms, drag/selection, saved drafts |
| Default Timing, Live Adjustments, Signal Control | Configuration / rule editor | all validation, safety/clearance, action semantics |
| AI Models, Dataset Review, Model Training | Registry/list/detail | model selection, labels, dataset and training lifecycle |
| AI Preview, Dataset Capture | Visual inspection / capture | overlay alignment, counts, source provenance, capture actions |
| Simulation Experiments, Traffic Analytics | Experiment / analysis | native and legacy workspaces, provenance, units, evidence exports and charts |
| Legacy Sources, Legacy Regions | Compatibility presentation | existing access and working behavior |

Templates are proposed layout conventions, not approval to move/delete controls or combine pages. For each page record current actions and states, before/after screenshot, adopted shared primitives, justified page-specific exceptions, regression coverage and result. Use the same visual treatment across legacy routes without exposing hidden routes or changing their semantics.

### 14.3 Implementation and closure sequencing

Keep UI00–UI06 IDs and dependency gates in §13.4. UI00: complete all-page inventory and current-HEAD baseline screenshots; map each page to a template and resolve only material owner design choices. UI01–UI04: implement shared roles and shell/primitives once, migrate existing consumers incrementally rather than fork classes. UI05: adopt templates across every existing page, one workflow group at a time, with existing control/action/state parity; consolidate duplicate page-level chrome and use a documented exception list. UI06: verify global consistency, no orphaned legacy visual styles, actual screenshots of all accessible pages and both legacy routes as applicable, desktop/narrow/zoom/touch/keyboard/error/stale states; compare against baseline, preserve required full checks and explicit owner Windows PASS. Do not mark complete on a build or screenshot alone. For all pages, track not reviewed / inventoried / migrated / tested / owner accepted independently. No functionality removal, data/API migration, new telemetry, or engine change as part of visual unification. Do not apply styling to simulated scene/road geometry as if it were UI chrome.

### 14.4 Global decision closure and remaining implementation checks

All known global owner decisions in §13 are resolved as of 13 December 2026, including status-bar overlay/height/handle, hybrid secondary navigation and its expanded-width spacing, Lato typography, workspace spacing, control sizing and responsive notification/dialog sizing. No further global design selection is required before UI implementation.

Remaining checks are implementation evidence: actual Lato weight availability/licensing/offline rendering; accessible activation and warning visibility; stable intrinsic sizing and responsive fallback; contextual action inventory and parity; full page inventory and baseline screenshots; derived semantic contrast; existing API and safety behavior. Use approved global rules directly for ordinary styling and preserve current workflow controls. Seek owner approval only if a material substitute, navigation change, workflow/layout rearrangement, safety-visibility change or conflicting requirement is identified. Do not infer approval of illustrative tools, new functionality or page-specific layouts.

Documentation only: no runtime edits, candidate increment, baseline change, branch consolidation, or physical authority. Existing implementation/qualification and owner acceptance gates remain in force.

### 14.5 Historical UI00 source-audit checkpoint — 13 December 2026 (superseded)

**Historical snapshot:** this records the pre-implementation UI00 source-audit checkpoint. Its interim UI00-in-progress status and pending browser-baseline statements were superseded by the subsequent UI00–UI06 implementation and local software validation recorded in §13.5 and [UI_REDESIGN_VALIDATION](UI_REDESIGN_VALIDATION.md). Retain the source inventory and feasibility observations as historical evidence; do not treat the interim blockers below as current status.

**IN PROGRESS, not complete.** Owner authorization covers UI00–UI06, not release promotion, public-road outputs, gate changes, or branch merging. Source inspected at exact feature HEAD `380dcceb43078e1c113a325b4d45efa2f0370779`; VERSION and passed_baseline both 0_6_4. Main independently advanced and is not the authorized working branch; comparison reported diverged (feature two behind/ahead counts in the tool response's base-to-head orientation: main ahead by 2 and behind by 10). No merge/rebase/force update. Recheck feature HEAD before each write. Previous source observations in §14.1 remain historical.

**Executed source inventory:** inspected App.tsx, AppShell.tsx, AppStatusBar.tsx, appNavigation.ts, four shared style owners (tokens/base/layout/components), all 18 registered page IDs (16 normal, including gated Simulation Experiments; two legacy), and three specialized workspace modules. The table records primary interactions/states seen in source, not exhaustive DOM action discovery, verified screenshots, or completed parity tests.

| Existing page ID | Source owner(s), interaction/state baseline | Migration/regression focus |
| --- | --- | --- |
| dashboard | DashboardPage: refresh health/status, camera/device error, navigation shortcuts | Preserve diagnostics and shortcuts |
| logs | LogsPage: refresh and backend event log | Preserve request IDs, errors |
| camera_settings | CameraSourcesPage: selected camera, saved profiles, create/save/connect/disconnect/remove/start/stop, simulation/native preview and sensor settings | Preserve selected source, busy and stale guards, preview geometry |
| camera_diagnostics | CameraDiagnosticsPage: diagnostic run, progress/report/error and transport evidence | Preserve diagnostic lifecycle and results |
| crosswalks | CrosswalksPage: select/add/remove, edit regions, assign cameras/pair, save/reload and simulation toggle | Preserve draft, region transforms and paired source |
| junction_network | JunctionNetworkPage: select junction/edge, add/remove, configure, connect links, save/reset, refresh, warnings | Preserve topology, drag/selection, stale observation |
| signal_timing | SignalTimingPage: timing values, reload/save, error/notice | Preserve protected timing validation |
| live_signal_adjustments | LiveSignalAdjustmentsPage: enable rules, thresholds, adjustment/cooldown, reload/save | Preserve safety constraints and rule identity |
| traffic_logic | TrafficLogicPage: tabs, mode/profile/dry run, save/reset, preview, phase ranges, scenario/condition editing, history/manual test | Preserve arbitration, protected phase bounds and provenance |
| simulation_lab | SimulationLabPage: scenario parameters, stored-run selection, execute/export/delete, tabs and pagination; NativeSimulationWorkspace/FakeJunctionDemoPage | Preserve independent engine/workspace, isolated demo authorization, experiment provenance |
| model_registry | ModelRegistryPage: filter, load/unload/default/delete/upload models, confidence and inference interval, status | Preserve managed model identity and validation |
| live_ai | LiveAiPage: source selection, refresh, boxes/labels/regions toggles, diagnostic/model/count states | Preserve source identity, frame freshness and overlay alignment |
| dataset_capture | DatasetCapturePage: session/tag/note, save/delete capture, preview/status | Preserve captured file identity and provenance |
| dataset_review | DatasetReviewPage: capture list/select, label class/edit/save/delete, build dataset; dirty/revision/image decode states | Preserve image/label identity, draft and destructive confirmation |
| train_export | TrainExportPage: training config, launch, review/models links and run state | Preserve admission, managed dataset and job state |
| traffic_analytics | TrafficAnalyticsPage: occupancy/flow tabs, time/region/class/scope filters, refresh/export/clear | Preserve units, provenance, destructive confirmation and chart semantics |
| camera_sources | CameraSourcesPage legacy composition | Preserve compatibility access, selected source and simulation controls |
| zone_editor | ZoneEditorPage legacy: geometry edit/new/select/undo/clear/apply/delete/save/restore | Preserve canonical coordinates and saved config |
| nested workspaces | CrosswalkRegionEditor: select/add/remove region, side/perspective/source/simulation controls, vertex drag, save/close; NativeSimulationWorkspace: isolated source selection; FakeJunctionDemoPage: scenario/explicit authorization/run/report/download | Keep specialized geometry and current authority boundary |

CSS owners: shared tokens/base/layout/components plus page-local crosswalksPage, junctionNetworkPage, signalRules, simulationLab, liveInference, datasetReview, trafficAnalytics, zoneEditor and crosswalkRegionEditor CSS imports. Additional nested component/CSS and actual DOM inventory are still required. Current app-level state owns health/API/camera/mode/detection/refresh and navigation; do not add polling for unavailable status metrics. Existing shell uses labelled fixed-width sidebar, mobile picker, header context and separate footer. Keep active page and source state stable during overlay expansion. No right-rail contextual action is authorized merely by this inventory: each candidate must delegate to the original action and preserve guards.

**Executed feasibility checks (local tools, not app/browser tests):** calculated WCAG relative luminance contrast for the approved three foregrounds against the three base surfaces: orange 7.38–9.42:1, primary text 12.52–15.99:1, secondary text 6.72–8.57:1. This does not qualify derived semantic, disabled, selected, border or focus colours. Inspected locally installed Lato Regular/Medium/Semibold TTF OS/2 weight classes 400/500/600 and GSUB tnum feature; all three present. Local package copyright lists OFL-1.1. These findings support feasibility, not verification of the eventual bundled assets, exact license attribution or offline browser font loading. No fonts copied into repository.

**Test mapping and blocker:** existing frontend package exposes `npm run test:data-access` (tests/frontendDataAccess.cjs; actual polling scope, API error, camera preview and experiment-run helpers), `npm run typecheck` and `npm run build`. Reuse existing offline regressions, seeded network evidence verification and real-clock Windows browser harnesses; locate exact page-level tests and extend them for §13.4 acceptance. Push CI [49076516891](https://github.com/henrywork059/AiTL/actions/runs/49076516891) on inspected HEAD had successful compile/structure and seeded-network job (producer and verifier), with backend/frontend job still running offline regressions when inspected; npm/typecheck/build were pending. No browser screenshot artifact was returned at that check. Do not infer full CI or browser PASS. Direct Git clone/ls-remote in current execution environment failed DNS resolution for github.com; no runnable repository checkout or installed app dependency tree is available. Thus no current-HEAD rendered baseline, DOM checks, build or app regression was executed locally. Complete these on a runnable checkout before closing UI00 or editing runtime UI. Do not skip the baseline to advance UI01. Review the current source revision and capture 1440x1000 and 600x900 (420px where applicable), ultrawide, keyboard/zoom/touch and critical/stale/error states. Record actual test paths, results, screenshots and parity exceptions. No material design exception identified from source review yet; no new owner design choice needed at this checkpoint.

Rollback: documentation checkpoint only; reverse the documentation change if needed, preserve runtime and accepted baseline. Subsequent application candidates must follow existing version and release-bundle rules, exact-SHA tests, owner PASS and safety gates.

## Earlier guidance index (sections 1–12)

The original general guidance has been merged into §15. These headings remain as compatibility references for older documentation; they are not a second active plan.

## 1. Product role

Consolidated into [§15.1, target product and navigation](#151-product-and-navigation-contract).

## 2. Navigation/page ownership

Consolidated into [§15.1 and §15.4, shared navigation and existing owner mapping](#151-product-and-navigation-contract).

## 3. Live AI / camera presentation

Consolidated into [§15.2, Vision and canonical coordinates](#152-map-and-live-source-semantics).

## 4. Traffic Logic presentation

Consolidated into [§15.2 and §15.4, decision inspection and protected workflows](#152-map-and-live-source-semantics).

## 5. Simulation Lab presentation

Consolidated into [§15.4, preserved research and experiment workflows](#154-migration-inventory-and-source-evidence).

## 6. Analytics presentation

Consolidated into [§15.3, historical data and metric semantics](#153-historical-analytics-contract).

## 7. Dataset/training/model tools

Consolidated into [§15.4, preserved dataset and model lifecycle](#154-migration-inventory-and-source-evidence).

## 8. Network/cooperation UI direction

Consolidated into [§15.2, schematic map, relationships and source semantics](#152-map-and-live-source-semantics).

## 9. Emergency/pedestrian/class explanation direction

Consolidated into [§15.2, contextual intelligence and verified evidence](#152-map-and-live-source-semantics).

## 10. Design-system rules

Consolidated into [§15.1, shared visual system and earlier decision reconciliation](#151-product-and-navigation-contract).

## 11. Loading/error/empty states

Consolidated into [§15.1, shared state and accessibility rules](#151-product-and-navigation-contract).

## 12. Safety wording

Consolidated into [§15.2 and §15.6, source/authority boundaries and release discipline](#152-map-and-live-source-semantics).

Corrective status through update 08 (source-review level, not acceptance): see FRONTEND_COMPLETENESS_AUDIT.md cumulative follow-ups. 73/176 complete; 95 partial; 1 missing; 7 blocked. Historical §15.7 baseline remains unchanged; latest runtime package is a local PC checkpoint bundle, not qualified deployment, and new geometry is schematic only.

Corrective status through update 09 (source review only): 75/176 complete, 93 partial, 1 missing, 7 blocked. FE03/FE05 now expose qualified class demand, explicit prototype outcomes, exact recorded frame joins and session-local controller reliability estimates. No hardware uptime or field measurements inferred. See FRONTEND_COMPLETENESS_AUDIT.md for requirement-level evidence.

Corrective status through update 10: 75/176 source complete; 93 partial; 1 missing; 7 blocked. Configuration compare-and-write and view-only preference persistence advanced; durable recovery and full shared data ownership remain open. See FRONTEND_COMPLETENESS_AUDIT.md.

Corrective status through update 11 (source review only): 78/176 complete, 90 partial, 1 missing, 7 blocked. The audit now reconciles all 93 formerly partial requirements with explicit closure gates. Pinned Vision, alert discovery and guided junction configuration advanced to source completion; exact CI and Windows/physical acceptance remain distinct.

Corrective status through update 12 (source review only): 82/176 complete, 86 partial, 1 missing, 7 blocked. Vision qualification, bounded observation grouping, exclusive map lifecycle and research gating advanced to source completion. Capture and semantic zoom remain partial; no calibrated road-region projection, physical confirmation or owner acceptance inferred. See FRONTEND_COMPLETENESS_AUDIT.md.

Corrective status through update 13A (source review only): 88/176 complete, 80 partial, 1 missing, 7 blocked. Vision capture regression passed on synthetic fixtures. Technology descriptions, stored methodology and engineering coordinate/expiry/stage evidence advanced. Workstream B not yet published at this reconciliation snapshot; no FE05 count change. Exact CI and owner acceptance remain separate.

Corrective update 13 combined A/B reconciliation (source review only): 90/176 complete, 78 partial, 1 missing, 7 blocked. FE05.11/12 source closed; FE05.03/10/15/16/20 remain partial. A exact functional standard/renderer CI passed; B combined standard/renderer pending at reconciliation. See FRONTEND_COMPLETENESS_AUDIT.md. No owner acceptance or physical capability inferred.

### Corrective execution sequencing exception (owner approved)

## Owner-approved corrective sequence restructuring (Update 06 frozen / 07 started)

FE00 remains 4 complete, 3 partial, 1 missing; no closure credit for reassignment. 474 migration intervals mapped. FE00.03 action parity: FE01 navigation/drafts, FE03/07 control and configuration actions, FE04/07 capture and model actions, FE05 analytics actions, FE09 diagnostics, FE11 research workflow and regression coverage. FE00.06 producer contracts: FE02/03 junction and controller, FE04 camera/tracking, FE05 flow/occupancy/telemetry, FE06/08 feature and decision evidence, FE09 diagnostics. FE00.07 nested parity: FE01 workspace lifecycle, FE02 renderer, FE07 region/configuration, FE11 simulation drafts, stored results and exports. FE00.08 historical rendered evidence remains missing. Update 18 reconciles all outstanding migration requirements after FE01–FE11; Update 19 consolidates final ledger/roadmap. Existing requirement IDs and denominator remain unchanged. No runtime qualification implied.

Update 07 initial FE01 corrections: persistent frame availability/staleness and paused simulation status in compact footer; accurate expand/collapse accessibility label and controls association; header controls both navigation and context; focus restored to rail toggle on workspace selection. FE01.05/.11 remain partial pending full layout/accessibility review; no new closure claimed. Candidate 0_7_0, baseline 0_6_5 unchanged. No tests, builds, typechecks, simulations or CI reruns.
