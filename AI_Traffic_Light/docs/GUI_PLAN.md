# PC Studio UI Guidance and Development Plan

Sections 1–14 provide durable UI guidance for the current PC Studio architecture. Section 15 is the open M.E.S.H. PC Studio and Simulator Development Plan, covering interface, simulator geometry, 3D assets and device/camera integration. This document does not own release state. The legacy filename is retained for existing repository references.

## 1. Product role

PC Studio is the local operator/developer/reviewer interface for:

- camera receiver and simulation;
- live inference/overlays;
- zones;
- traffic logic and decision explanation;
- occupancy/flow analytics;
- Simulation Lab experiments;
- dataset capture/review;
- training/model registry;
- settings/logs.

Future multi-intersection UI should extend these patterns rather than create a separate unrelated application.

## 2. Navigation/page ownership

`App.tsx` coordinates navigation/top-level shared state. Page-specific state/behavior belongs in `src/pages/`, reusable presentation in `src/components/`, API access in the typed API layer, and common scheduling/error behavior in shared libraries.

Current function availability belongs in `PC_STUDIO_FUNCTION_LIST.md`; exact candidate details belong in `START_HERE.md`.

## 3. Live AI / camera presentation

The live frame is the primary visual surface. Preserve alignment between:

- source frame;
- detection boxes/labels;
- saved zone geometry;
- simulated signal overlay.

Canonical boxes/zones must not be overwritten with browser/canvas coordinates. Display scaling is presentation-only.

Useful controls/status should be compact and task-oriented: source state, model/confidence/visibility, zones, phase/decision, capture, and diagnostic status. Avoid covering important roadway/crossing regions with oversized chrome.

## 4. Traffic Logic presentation

Traffic Logic should separate concerns with compact tabs/panels:

- Live Decision;
- Signal Timing;
- Scenario Rules;
- Test & Safety;
- History.

Scenario editing should use a list + selected editor rather than expanding every scenario into one long form. Show rank, trigger conditions, response, target phases, persistence/cooldown, and current eligibility/winner explanation.

Explainability should be readable first, with detailed observed values/context available on demand. Do not dump raw controller state into the main view.

## 5. Simulation Lab presentation

Keep the experiment workspace bounded to one practical page using:

- top-level run controls;
- stored-run selector;
- Summary / Waiting & queues / Throughput / Signal behavior / Raw samples tabs;
- toggles/dropdowns for mode/sample display;
- pagination/internal scrolling for raw samples.

Prefer comparisons that show Fixed vs Adaptive (and later Independent vs Cooperative) with clear metric direction/units and configuration snapshot. Do not imply synthetic results are public-road performance evidence.

## 6. Analytics presentation

Keep **Occupancy** separate from **Flow / Tracks** because they have different semantics. Make units/data source clear and avoid combining sampled counts into throughput.

When future network metrics appear, distinguish configured topology, transfer events, arrival predictions, and network aggregates.

## 7. Dataset/training/model tools

Dataset Capture, Review/Label, Training, and Model Registry are working prototype workflows, not placeholder pages. UI changes should preserve explicit destructive confirmation, status/error visibility, and separation between source captures, labels, managed datasets, training runs, and model registry state.

## 8. Network/cooperation UI direction

The current network foundation is API/config-first. A later network UI should support generic N-intersection topology without hard-coding exactly A/B.

Recommended grouped views:

- **Intersections** — ID, label, sources, zones/profile, enabled state;
- **Links** — source/destination approaches and prototype travel time;
- **Live network** — per-intersection state + neighbour/arrival context;
- **Decision details** — why a local/cooperative scenario won;
- **Network experiment** — same-seed comparison and aggregate metrics.

Do not show configured links as animated measured traffic until explicit transfer events exist.

## 9. Emergency/pedestrian/class explanation direction

Future views should expose context without adding a separate dashboard for each capability. Reuse structured decision details with compact sections for:

- pedestrian demand/service/clearance;
- vehicle classes;
- neighbour context;
- emergency event/priority lifecycle;
- resulting bounded action and timing.

Every source should show provenance where confusion between AI/simulation/manual input is possible.

## 10. Design-system rules

Use the shared design-system tokens/components. The implemented runtime uses the approved dark-only Carbon & Orange design in §13, including local Lato typography; legacy light/dark/system appearance is historical. Preserve semantic action states, readable contrast and bounded density.

Avoid page-local neon/gradient styling, giant decorative cards, excessive rounded containers, or color used without semantic meaning.

## 11. Loading/error/empty states

Every data-dependent page should have meaningful states for:

- loading/refreshing;
- no source/data/config;
- stale/unavailable observation;
- backend/API error with useful error/request context;
- destructive-action confirmation/result;
- simulation/manual source labeling where relevant.

Fallback presentation must not hide a real backend mutation error.

## 12. Safety wording

Signal graphics, phase labels, network links, emergency test events, and decisions are simulation/prototype displays. UI copy must not imply physical/public-road signal authority.

## 13. Owner-selected interface redesign — 12 December 2026 (U01/U02)

**Status: design elements 01–16 approved 12 December 2026; UI00–UI06 implemented and locally software-validated 12–13 December 2026, merged in PR #15 and included in owner-accepted stable `0_6_5`. See [PATCH_0_6_5](PATCH_0_6_5.md) for dated evidence and remaining manual/physical qualification. The original implementation records below describe their historical feature-branch context.** This section specifies the Carbon & Orange redesign. It supersedes conflicting earlier visual *targets* in this document during `UI01–UI06` implementation while preserving existing functionality, API contracts, camera/region coordinates, safety boundaries, and release gates. See [ROADMAP](ROADMAP.md) for sequencing and [PC_STUDIO_DESIGN_SYSTEM](PC_STUDIO_DESIGN_SYSTEM.md) for the reconciled Carbon & Orange implementation reference; [UI_REDESIGN_VALIDATION](UI_REDESIGN_VALIDATION.md) records exact local commands, commits, screenshots and limitations.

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

- `src/styles.css` imports tokens/base/layout/components; reuse these owners. At this historical pre-redesign source-audit checkpoint, `tokens.css` had system-adaptive light/dark slate/mint, Segoe UI, 252px sidebar, 40px control minimum and 4px spacing ramp. This is not the current token specification. Preserve independent chart/scene and semantic roles.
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

<a id="15-owner-requested-ui-refinements--16-december-2026"></a>

## 15. M.E.S.H. — PC Studio and Simulator Development Plan — 16 December 2026

**Status: OPEN — planning only; owner intends to continue the review later.** Do not implement these items yet or treat them as a complete development scope. Preserve §13 approved design, existing functions and release/safety gates. UI refinements are independent of the simulator renderer migration; the additional simulator device/camera requests below must be integrated with the actual active renderer and existing source contracts.

| ID | Owner-reported issue | Planned correction |
| --- | --- | --- |
| UI-R01 | Sidebar extension does not slide smoothly. | Animate expansion and collapse of the left and right navigation rails; inspect shared shell transitions and intrinsic right-rail measurement. Preserve the approved overlay behavior and stable icon anchors. |
| UI-R02 | The left rail contains an unnecessary "M.". | Identify and remove the redundant visible mark and reclaim its occupied slot/spacing. Preserve required accessible names, navigation controls and application branding elsewhere. |
| UI-R03 | Left navigation icons do not occupy square areas when collapsed. | Make each collapsed navigation button's usable area square, based on the resolved available inner rail width (after padding); center its SVG horizontally and vertically. Preserve selected/hover/focus states and stable icon positions during expansion. |
| UI-R04 | Collapsed left and right navigation rails occupy too much space. | Reduce each collapsed rail from 5% to 3.5% of viewport width. This supersedes the collapsed-width targets of §13.1 elements 01 and 04 for future implementation; retain expanded left width 16%, right content-fit behavior and existing accessibility overrides. |
| SIM-R01 | M.E.S.H. roadside device should be present in the simulator. | Integrate the approved M.E.S.H. device model into the actual simulation scene(s), not merely a preview or decorative overlay. Verify the approved asset and its availability at implementation time. |
| SIM-R02 | Simulated camera view should originate from the M.E.S.H. device. | Bind each associated simulated camera to the device lens position and orientation through a shared device-local camera mount transform. |
| UI-R05 | Top bar extension should be toggleable by double-clicking. | Double-click the non-interactive header surface/handle to toggle expansion and collapse; retain the chosen state after pointer exit. Supersedes the hover-only behavior of §13.1 element 02; provide keyboard and touch toggle alternatives. |
| UI-R06 | Top bar is too tall. | Reduce nominal expanded height by one percentage point, from 6% to 5% of viewport height; retain the 0.5% collapsed visual height, accessibility overrides and existing workspace push behavior. |
| UI-R07 | Simulator mode button should be icon-only. | Replace the visible text label with a recognizable SVG icon in the existing header simulator-mode control. Preserve existing callback, active/inactive state, gating, tooltip, accessible name and disabled/busy semantics. |
| SIM-R03 | Simulated roads are too short. | Extend incoming and outgoing road segments and corresponding simulation paths, preserving junction/crosswalk dimensions, lane widths, connectivity and signal positions. Determine suitable lengths after inspecting current geometry and demand; no fixed length or multiplier is approved yet. |
| SIM-R04 | Integrate the latest 3D models. | Audit and integrate the latest owner-approved vehicle, pedestrian, signal and M.E.S.H. device assets into the actual active simulation camera and applicable native renderer, not only asset files or standalone previews. Preserve approved variants and exclusions. |

### 15.1 Proposed interface implementation details (not separately owner-approved)

- Inspect current `AppShell.tsx`, shared layout CSS/tokens, navigation constants and closest shell/browser regressions at the eventual implementation HEAD. The owner reports symptoms; root causes have not yet been verified.
- Prefer a shared CSS transition token, initially 200–250 ms with smooth easing, reversible mid-transition and disabled or substantially shortened for `prefers-reduced-motion`. Resolve intrinsic expanded right-rail width before animating; avoid width feedback loops, label flicker, pointer gaps and repeated hover oscillation.
- Use 3.5% viewport width for each collapsed rail (UI-R04 supersedes the earlier 5% target); retain the 16% expanded left-rail target and right-rail content-fit behavior; retain keyboard/touch toggles, full expanded labels and narrow/zoom accessibility fallbacks. No new dependencies anticipated.
- Use a square icon-button footprint, not a stretched SVG. If the resolved rail width cannot accommodate an accessible target, use the existing responsive/accessibility fallback; do not make targets unusably small.
- Keep overlay rails out of workspace layout calculations; no camera/region coordinate changes, component remounts, simulation resets, API changes, or physical-output changes. Header changes are limited to UI-R05–R07; preserve footer behavior.

- For UI-R05–R06, use a single header expansion state; double-click toggles it on the header's non-interactive surface or accessible expansion handle without invoking child buttons. Hover or pointer leave must not override the selected state. Keep keyboard Enter/Space and a practical single-tap touch alternative via an accessible toggle, especially when the visual strip is only 0.5% high. Preserve focus, existing utilities and critical-warning visibility. Animate the existing header push transition smoothly, respecting reduced-motion preferences; do not remount stateful workspaces. Expanded height targets 5% of viewport height, not a 1% relative reduction from the old value; use intrinsic/accessibility overrides when required.
- For UI-R07, reuse the existing simulator-mode action and shared icon-button styling; choose a clear simulator-related icon at implementation time, with visible active/inactive indication that is not color-only, accessible state/label and tooltip. No changes to simulation engine selection, mode semantics, visibility gating, controller authority or the underlying action.

### 15.2 Interface acceptance checks for future implementation

- Inspect actual browser recordings or sequential screenshots of both rails opening, closing and reversing while hovered/focused; confirm smooth motion, no flicker, and reduced-motion behavior.
- Confirm no visible redundant "M." or empty former branding slot remains on the left rail; required accessible labeling remains intact.
- Assert collapsed navigation button width equals height within 1 CSS px, SVG centers align, and icon anchors remain stable across both states. Check representative desktop, ultrawide, narrow/touch and zoomed viewports.
- Verify full expanded labels, keyboard/focus/touch operation, selection and all existing routes; measure unchanged workspace bounds during rail transitions and verify camera/native simulation state remains mounted and critical warnings visible.
- Assert both collapsed rails target 3.5% of viewport width at representative desktop sizes; document any accessibility/responsive overrides and retain the expanded sizing rules. At 1440 CSS px viewport width the nominal target is 50.4 CSS px per rail, before responsive overrides.
- Verify header double-click toggles once in both directions, remains stable after pointer leave, and does not propagate through child actions; verify keyboard/touch activation, focus, reduced motion, nominal 5% expanded / 0.5% collapsed heights, responsive exceptions and existing workspace push semantics.
- Verify simulator-mode button has no visible text label, retains an accessible name/tooltip and correct state, and invokes the original action once; check existing simulation-tool gating, busy/disabled behavior and no unintended mode or authority changes.
- Run focused shell/browser regressions, frontend typecheck/build and applicable candidate gates; record actual evidence and owner Windows acceptance separately.

### 15.3 Simulator device and camera integration — proposed implementation and acceptance

- Audit the actual selected simulation engine, model inventory and camera-rendering path at the eventual authorized HEAD; reuse the owner-approved M.E.S.H. model if available and verify its geometry, units, orientation and license/provenance. Do not claim an asset exists or is integrated until verified. If unavailable, retain the compact white roadside enclosure with orange/blue accents as the design direction and obtain approval for material geometry changes. The device is a simulation concept, not evidence of an installed product.
- Place device instances at plausible configured roadside mounts facing their assigned road/crosswalk; do not hard-code a single junction, arbitrary lens height, focal length or camera count. Retain existing camera IDs/assignments and configurable calibration. Represent each device pose and its associated lens mount in a shared coordinate system; derive the camera world pose by composing the device world transform with its lens-local transform. Update the associated view when the device is moved or rotated. Lens optical axis must point out of the enclosure, avoiding self-occlusion or a view from behind/inside the housing; verify camera clipping and field of view. Preserve existing user/editor camera controls and non-device/manual compatibility sources; distinguish an overview/editor viewpoint from a device-mounted camera feed.
- Integrate with the actual ordinary simulation-camera path and applicable native renderer/shadow scene; reuse model/pose ownership where practical rather than adding a second independent scene. Retain fallback behavior and report unsupported renderer capabilities instead of silently showing a mismatched camera pose. Preserve vehicle/pedestrian/signal models, movement, lifecycle, observations, timing, detection/region alignment, output resolution, source provenance and all safety/control boundaries. No new perception, real camera calibration or physical authority is implied.
- Validate actual scene model visibility, lens origin and optical axis against deterministic geometry fixtures (including translated/rotated device poses and multiple independent camera assignments); compare screenshots of the exterior overview and corresponding live simulated feed. Verify no housing obstruction, correct camera source identity, coordinate transforms and existing view/fallback functionality, no duplicate/reset entities or changed signal behavior. Run applicable renderer, source, browser and candidate checks; distinguish simulation tests from real hardware evidence.

### 15.4 Road extension and latest-model integration — proposed implementation and acceptance

- SIM-R03: inspect authoritative lane/road topology, engine configuration (including applicable SUMO network inputs), coordinate units, spawn/despawn boundaries, vehicle paths, queue storage and renderer extent. Lengthen incoming and outgoing road segments in the actual simulation geometry and corresponding visual geometry; preserve junction core, lane widths, crosswalk geometry, stop lines, lane connectivity, signals and protected movements. Use one coherent geometry source or explicitly validated engine/renderer mappings. Do not merely enlarge decorative road surfaces. Determine appropriate length per approach from existing geometry, camera coverage, expected queues and computational constraints; no fixed length or multiplier has been selected by the owner. Retain existing camera identity and recalibrate projected region coordinates only through established validated mechanisms where needed; do not silently overwrite saved calibration or user geometry.
- Move entry/exit boundaries and associated path/marking geometry coherently; preserve movement continuity, speed units, demand semantics, IDs and entity lifecycle. Validate no teleportation, clipping, premature despawn, out-of-bounds paths, artificial queue truncation, conflicting signal movements or changes to pedestrian clearance. Longer roads may affect travel time, queues, run warm-up and throughput measurement: record changed geometry and controlled comparison settings; do not compare unlike baselines or assert performance benefits without executed tests. Check deterministic trajectories and queue behavior at both ends, multiple approaches and both applicable engine/render paths; inspect overview and camera screenshots and rendering load.
- SIM-R04: build a source-checked inventory of latest owner-approved visual assets and revisions at the eventual authorized HEAD, including vehicle meshes/livery variants and owner-approved removals, pedestrian meshes, traffic-light meshes and the M.E.S.H. enclosure/lens mount (SIM-R01/R02). On inspected main SHA `e0dc19c88920696fb1912d7e1028852144289b80`, the tree contains `vehicleMeshes.ts`, `vehicleModelAssets.ts`, `pedestrianMeshes.ts` and `signalMeshes.ts`; filename presence is not proof of approved revisions, model completeness or actual runtime use. Verify the device asset independently. Do not import unapproved variants, reintroduce removed vehicle classes, or change unrelated demand/class semantics without review.
- Trace ordinary simulation-camera rendering, actual engine/renderer selection, native SUMO/shadow rendering and retained manual/editor/fallback paths to the model factories and asset mappings. Reuse validated shared assets where possible; ensure deterministic model/variant assignment and correct units, axes, bounding extents, material/livery, lens transforms and signal-state mapping. Preserve current movement, tracking/observation semantics, simulation authority, fallback contracts and all safety gates. Document unsupported fallback visual fidelity explicitly rather than silently claiming parity or defaulting to obsolete geometry where the approved renderer is supported.
- Validate actual running views (not only isolated previews): each supported approved model/class and livery, pedestrian movement, traffic-light phase display, device lens view, geometry/lifecycle consistency, fallback behavior and correct renderer selection. Record exact asset revisions, focused deterministic tests, screenshots, frontend typecheck/build and applicable engine/browser/candidate gates. Owner Windows PASS remains separate; no physical actuation or field qualification.

**Resume point:** continue collecting owner observations under this section before finalizing implementation scope. Documentation-only record; no runtime modifications, candidate increment, baseline promotion, merge or physical actuation authorized. At recording time the designated feature branch was candidate `0_6_6` with baseline `0_6_5`; main independently reported candidate `0_6_8`. Recheck the authorized implementation target and release status before coding.

Follow-up on 16 December 2026: UI-R04, SIM-R01 and SIM-R02 added at owner request. At this follow-up the feature candidate remains `0_6_6` and main independently reports `0_6_11`; passed baseline remains `0_6_5`. Reconcile the authorized target before eventual implementation; no branch consolidation or release-state changes in this documentation update.

Further follow-up on 16 December 2026: UI-R05–R07 added. Interpret the requested top-bar height reduction as one percentage point of viewport height for the expanded state; preserve the previous collapsed visual height. Double-click is interpreted as a persistent toggle replacing hover-only expansion. Both interpretations are recorded for owner review. Planning remains open; no runtime or version change.

Further follow-up on 16 December 2026: SIM-R03 and SIM-R04 added. Road lengths remain an implementation design parameter to be reviewed; asset revisions and actual runtime integration remain unverified. Planning only; no runtime or release changes.
