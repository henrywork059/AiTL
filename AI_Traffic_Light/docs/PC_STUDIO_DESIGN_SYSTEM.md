# M.E.S.H. PC Studio — Carbon & Orange design system

The current map-centred frontend follows the approved [GUI_PLAN §15](GUI_PLAN.md#15-owner-approved-map-centred-frontend-target--17-december-2026-fe00fe11). The FE00–FE11 implementation is tracked in §15.7 and remains subject to qualification and owner acceptance. [GUI_PLAN §13](GUI_PLAN.md#13-owner-selected-interface-redesign--12-december-2026-u01u02) and the dimension tables below retain the earlier UI00–UI06 design history. Shared Carbon & Orange tokens, Lato typography, accessible controls and semantic colours carry forward. [VERSION](../VERSION) records release authority.


## Current application composition

The default Network workspace hosts a Three.js schematic with independently positioned junctions and logical connections. Operation, Configuration and Engineering each expose four workspaces. Junction inspection and Vision open in context. Physical and synthetic observations retain their source labels, and stale or unavailable values are displayed as such. The map is a schematic and does not imply continuous roads between sites.

The shell owns workspace navigation and Presentation View. The existing services own camera, history, configuration and safety data. Presentation changes the display only. Read-only engineering views link to explicit existing tools for changes. The older shell dimension and navigation descriptions below are historical where they differ from §15.

## Visual roles and typography

| Role | Value |
| --- | --- |
| Workspace | `#191919` |
| Navigation | `#232323` |
| Panel | `#2D2D2D` |
| Primary accent | `#FFAB63` |
| Primary text | `#F4F4F4` |
| Secondary text | `#B5B5B5` |
| Raised surface | `#343434` |
| Input/control boundary | `#939393` |
| Focus | Primary accent, 3px outline with 2px offset |

Dark-only appearance applies regardless of OS light/dark preference. No appearance preference is overwritten in saved runtime settings. Success, warning, danger and information roles remain separate from the accent; neutral metadata is neutral. Green never serves as an implied health default. Traffic lamps, camera overlays, charts and region-selection tints retain their own semantic palette.

Use locally hosted Lato, normal style, genuine weights 400/500/600/700. Body: `0.875rem` (14px at the browser's standard 16px root), weight 400, line-height 1.4. Page title: `1.3125rem`, weight 600. Panel title: `1.00625rem`, weight 500. Status/tooltips: `0.7875rem`. Tabular numerals are requested where supported. `font-synthesis: none` prevents fake weights. Segoe UI/system sans handles missing glyphs or failed fonts. Preserve browser text scaling and zoom; do not force a 14px root and then reduce the body a second time.

Fonts are retained under `frontend/public/fonts/lato/`, with SIL OFL 1.1 and source/conversion attribution. The author's font metadata verifies each actual weight and embedded licence. WOFF2 conversion preserves glyphs; there is no external font request at runtime. Edge platform-font inspection verified actual Lato Semibold rendering, and Segoe UI Semibold when WOFF2 requests were deliberately blocked. Font loading, offline use, light-system preference, real browser 110% zoom/restoration, 200% text scaling and fallback were executed; see [validation](UI_REDESIGN_VALIDATION.md).

## Shell and dimension rules

| Element | Implementation/ownership |
| --- | --- |
| 01 Primary navigation | `AppShell.tsx`, `appNavigation.ts`, `layout.css`: 5vw collapsed, 16vw hover overlay, with 48px collapsed/196px expanded usability floors; group icons and complete expanded labels; explicit keyboard/touch toggle. |
| 02 Application header | Same shell: .5dvh preferred collapsed, 6dvh expanded; 40px/72px intrinsic activation/content floors. Expansion pushes content. Branding, source/API context and Simulation tools remain available. |
| 03 Status bar | `AppStatusBar.tsx`: .5dvh/3.5dvh preferred, minimum 44px activation/warning area; overlays content. Physical-output restriction and disconnected API state remain visible. |
| 04 Secondary navigation | Active group's existing pages only; 5vw collapsed, content-width expansion, preferred 30vw maximum with narrow-label fallback. Overlay, full single-line labels, explicit toggle. |
| 05 Workspace | `layout.css`: 2vw outer spacing, 1.5vw panel gaps/radius with intrinsic floors, container-based reflow and document scrolling. |
| 06 Page heading | Centred title, preferred 5dvh/minimum 44px, no shell breadcrumb/description. Workflow actions remain labelled in their owning workspace. |

Percentages are preferences, not grounds for inaccessible hit targets. Navigation overlays reserve only collapsed footprints. Header expansion changes the workspace's vertical position; status expansion does not. Shell styling and expansion never key/remount a camera, editor or simulation owner. `APP_SECTIONS` order, all page IDs, hidden simulation gating and legacy cases remain intact. Supported source/context data comes from existing owners; CPU/RAM/model telemetry unavailable to the shell is explicitly Unavailable. Last-reported source/frame labels distinguish snapshots; stale frames are labelled Stale and simulation faults remain visible while collapsed. Recent-error count denotes the bounded recent-log snapshot, not a fabricated total. No telemetry polling was added.

## Shared presentation and overlays

| Elements | Current behavior |
| --- | --- |
| 07 Panel headers | Centred divider treatment, SVG title mark, 6% preferred height with intrinsic floor; descriptions/actions can reflow. |
| 08 Actions | Pill controls; dominant primary fill, secondary outline, labelled SVG/mask icons, explicit destructive styling and visible focus. Long controls reflow when necessary. |
| 09 Inputs | Label above outlined pill field; native checkbox behavior styled as a toggle, with forced-colour native fallback. Validation, bounds and callbacks remain with the page. |
| 10 Tables/lists | Striped rows, sticky column headers, selected fill, contained scrolling. `DataTable.tsx` provides numeric/text sorting of a copy and keyboard selection with stable domain IDs; detection table adopts it. Semantically ordered phase/metric tables keep their intentional order. Phase table scrolls rather than reducing labels to single letters. |
| 11 Status | Full text and SVG status mark; neutral by default, explicit semantic tint. Safety never depends on colour alone. |
| 12 Notifications | `Overlays.tsx`: bottom-right, preferred 35vw, oldest nearest edge; duplicate suppression, 10s info/success timeout with countdown and hover/focus pause; explicit dismissal for warnings/errors. Existing inline context is preserved. Persistent safety is independent of toasts. |
| 13 Dialogs | Native modal `dialog`, preferred 55vw width, adaptive scroll, 55% backdrop; named/described, safe Cancel initial focus, focus trap/restoration, Escape/close cancels. Destructive/unsaved prompts require explicit approval and do not dismiss via accidental backdrop click. |
| 14 Tooltips | Shared delegated contextual layer for title/data-tooltip owners; 1500ms hover, immediate keyboard/touch alternative, viewport-aware top/bottom placement and arrow. Essential information remains visible outside the tooltip. |
| 15–16 Appearance/type | Shared tokens/base styles and self-hosted Lato described above. |

All 19 synchronous confirmation calls were replaced with awaited `confirmAction` calls. No backend mutation occurs before approval; prompt text retains the affected object and consequence. Confirmations queue within one overlay owner. Browser fixtures now interact with the real dialogs and scope readiness to workspace content, excluding retained toast history.

## Workspace adoption and ownership

| Group | Existing owners preserved | Layout treatment |
| --- | --- | --- |
| Overview | DashboardPage, LogsPage | Device facts, status cards, grouped system checks; bounded scrolling logs stack on narrow screens. |
| Devices | CameraSourcesPage/CameraSettingsPage, CameraDiagnosticsPage | Status/source strip, undistorted media region, setup beside preview where space permits; diagnostic facts stack. |
| Network | CrosswalksPage, CrosswalkRegionEditor, JunctionNetworkPage | Saved lists, editable schematic/network and source facts; narrow reflow, separate coordinate plane, unchanged pointer transforms. |
| Signal | SignalTimingPage, LiveSignalAdjustmentsPage, TrafficLogicPage | Protected timing table scroll, labelled forms/toggles, preserved scenario tabs, decision/status hierarchy. |
| AI Lab | ModelRegistryPage, LiveAiPage, DatasetCapturePage, DatasetReviewPage, TrainExportPage | Full model identities, original-ratio preview/annotation, intrinsic toolbar wrapping, saved capture list, training forms and independent run status. |
| Simulation/analytics | SimulationLabPage, NativeSimulationWorkspace, TrafficAnalyticsPage | Intrinsic experiment form, wide demand-model field, stacked narrow header, retained charts/tables/exports and simulation lifecycle. |

`App.tsx` lazily imports workspaces, with a Suspense loading state. Source IDs, polling ownership, API/error/request-ID contracts, saved data, legacy simulation default and engine lifecycles are unchanged. Static production and trial exports build successfully. Heavy scene code is deferred from the entry bundle; no runtime FPS/latency improvement is claimed.

## Accessibility, review and rollback

Preserve high contrast, reduced motion and Windows forced-colour rules. Text contrast targets 4.5:1 and meaningful control boundaries 3:1; deterministic checks cover text, accent/on-accent, semantic states and chart colours. Colour is never the sole state indicator. Use safe wrapping and contained table scrolling; preserve camera/image aspect ratio and canonical region coordinates. Current selected region interiors retain their existing low-opacity tints and selected outline/handles; live detection/simulation overlays remain independent.

Implementation is divided into reversible local UI01–UI06 commits recorded in [validation](UI_REDESIGN_VALIDATION.md). Revert dependent packages in reverse order if rollback is required, preserving untracked/runtime files. Do not reset/clean the repository, change VERSION/baseline, or include runtime data in source commits. No physical-output, research/holdout or S04 migration authority is granted by this redesign.
