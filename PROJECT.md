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
| C04.03 | Home junction view, compatible 3D assets and on-demand rendering |
| C04.04 | Per-junction simulation controls in Settings and synchronized Home status |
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

Deferred: physical camera AI, ESP32, cooperative junction control, adaptive/emergency control, historical analytics, SQLite/CSV, advanced 3D effects, user accounts, remote access and dynamic plugins. Preserve mandatory safety restrictions. Checkpoint grouping is not evidence of source completion.

## Road model correction (RM01–RM07)
Source review at f67390f: current world uses a 60-unit longitudinal path for all entities, including pedestrians; both vehicle lanes move in the same direction. Renderer uses a 62-by-8 road box, grey crossing rectangle and box entities; no visible stop lines, kerbs, pavements or signals. Occupancy uses longitudinal point positions. These are source findings, not runtime measurements.

Each simulated world models one Hong Kong-style midblock signal-controlled pedestrian crossing, two opposing vehicle lanes with left-hand traffic, bidirectional perpendicular pedestrian paths, no junction or additional crossing. Use one shared metric geometry for headless simulation, observation, safety and on-demand rendering. Render actual world coordinates, headings and effective signal states.

Proposed configurable simulation defaults (not statutory standards or surveyed dimensions): road length 80 m; lane width 3.5 m; carriageway 7 m; pavement 2.5 m each side; total width 12 m; crossing width 4 m; stop-line setback 2 m; vehicle speed 30 km/h; walking speed 1.2 m/s. Verify geometry consistency and adjust as needed; no physical deployment authorization.

| ID | Correction |
|---|---|
| RM01 | Shared road geometry, dimensions and coordinate system |
| RM02 | Opposing left-hand vehicle paths and bidirectional perpendicular pedestrian paths; continuous movement and stable IDs |
| RM03 | Direction-specific stop lines, spatial conflict zones, footprint-aware occupancy and vehicle-length-aware spacing; preserve clearance and safe transitions |
| RM04 | Road surface, centre line, crossing markings, pavements, kerbs, dropped kerbs and tactile paving |
| RM05 | Correctly oriented vehicle and pedestrian signal models; display actual effective phase; reuse TL-01-R1 if compatible |
| RM06 | Reuse approved compatible vehicle and human assets; verify availability and disclose any fallback |
| RM07 | Synchronize rendering with authoritative simulation positions, headings, geometry and signals; preserve headless lifecycle |

Implement as one coordinated correction, not seven separate sessions. Preserve existing contracts where practical, standalone simulator separation, direct simulated observations without AI, virtual-only actuation, and mandatory safety restrictions. Owner PC validation pending. Candidate 0_0_1 remains unaccepted; documentation alone does not change version or establish PASS.

## Homepage city overview (HP01–HP12)
Home is the competition presentation workspace. Judges can follow either junction from its map card to Observation and back. Show the same source, phase, counts and crossing occupancy on both views. Missing or stale data must never appear as zero traffic or a clear crossing. Navigation includes Home, Observation, Control and Settings. Both simulated and future physical junctions share observation and display contracts with explicit source labels. Camera AI is reserved for physical sources.

| ID | Approved decision |
|---|---|
| HP01 | Simplified isometric miniature city |
| HP02 | Automatic seamless zoom-based replacement with existing live 3D junction view |
| HP03 | Configurable miniature city |
| HP04 | Floating junction information cards |
| HP05 | Immersive city workspace with compact controls |
| HP06 | Fixed isometric camera; pan and cursor-centred zoom, select, double-click to focus, reset overview |
| HP07 | Expand floating cards for essential details; reuse existing Observation, Control and Settings pages |
| HP08 | Lightweight interactive SVG city plus existing on-demand 3D renderer |
| HP09 | Configuration-based junction IDs, positions, orientations, road connections and deterministic decorative buildings; no graphical editor |
| HP10 | Selection-based updates: all cards slow, selected junction faster; proposed 1 Hz and 5 Hz respectively, active 3D up to 30 FPS |
| HP11 | Soft-colour miniature city, simple procedural buildings and restrained shadows |
| HP12 | Unified city with explicit physical/simulation source labels; no separate dashboards |

Acceptance: default home displays the lightweight city, floating cards with junction identity, health, vehicle/pedestrian counts, current effective phase and source; unavailable/stale values explicitly marked, never fabricated. Expand selected card for freshness and available controller/decision details; link to existing module pages without duplicating controls. Health colours distinct from signal indications. Zoom automatically activates detailed 3D only for a supported operational junction, matching fixed camera orientation and location as closely as practical; use hysteresis to avoid repeated creation/disposal. Zoom out or leave page releases scene and rendering timers without resetting or stopping headless simulation. Keep critical warnings accessible irrespective of selection. Reuse existing geometry, observation contracts, configuration and rendering lifecycle; no new engine, dependencies, GIS, data transport or scheduling framework. Static city geometry changes only with layout configuration. Frequencies are proposed defaults, not benchmarks; controller and simulation timing independent of UI.

Current scope: five independent simulated midblock crossings (`J01`–`J05`) running continuously in headless mode without cooperative signal control; other decorative roads/buildings are not independently simulated junctions. Homepage supports cursor-centred wheel zoom, drag-to-pan, touch pinch/pan, reset view, hysteresis LOD transitions, and view-dependent decorative building occlusion. Do not invent physical feeds, counts or cooperative multi-intersection control. Physical integration remains deferred. Focus or zoom to show 3D on Home. Reset or zoom out to hide it. Settings owns local start, pause, step and seeded reset. Preserve standalone simulator separation and safety restrictions. Owner PC validation required; no routine test execution under AGENTS.md.


## Antigravity continuation plan (U01–U09)
Planning date: 2026-12-24. Starting source checkpoint: cac79a6. Candidate 0_0_1 is unaccepted. This plan authorizes no release promotion or physical actuation. U01–U03 are routine refinements within existing approved scope; U04–U09 are proposed packages requiring owner approval before implementation. Do not treat this plan as evidence of implementation.

| ID | Implementation scope | Observable acceptance |
|---|---|---|
| U01 | Correct owner-reported defects; inspect actual glTF vertex colours, asset routing, cache invalidation, model orientation and fallback. Preserve approved dimensions and movement. | HK minibus cream body/green roof in both views; other assets unchanged; no missing models or stale livery. |
| U02 | Refine existing city framing, selection, pan/zoom and on-demand 3D transitions; fix demonstrable overlap and continuity defects. Reuse current SVG and scene owners. | Five selectable junctions, stable traffic IDs/positions, responsive interaction, no duplicate scene/timer owners or world reset. |
| U03 | Refine Home/Observation consistency, selected-junction status, freshness and navigation; eliminate misleading empty/stale values and redundant UI work. | Same source/phase/counts across views; explicit unavailable state; source isolation; warnings retained. |
| U04 | Proposed: bounded demand-responsive policy alongside fixed-time baseline; minimum/maximum greens, pedestrian service and fairness; preserve independent simulator interlocks and fallback. | Explainable decisions, safe transitions and reproducible baseline comparison; no conflicting permissions. |
| U05 | Proposed: independent controller state, leases, policy configuration and recovery per J01–J05; preserve source identity and isolation. | Commands cannot cross junction boundaries; one failure does not corrupt another; all control remains virtual. |
| U06 | Proposed: coordination based on explicit network topology and qualified observations; current independent worlds do not establish connected traffic flows. Design topology/transfer contracts before coordination. | Reproducible network scenarios, local safety priority, stale-neighbour fallback; no unsupported corridor benefit claims. |
| U07 | Proposed: physical camera ingestion, calibration, tracking and observation adapter; design camera AI separately with owner. No AI on simulation feeds. | Explicit physical source, freshness, calibration and uncertainty; privacy safeguards; observation-only until separately authorized. |
| U08 | Proposed: durable bounded history and comparable baseline/adaptive metrics with source and policy attribution. | Traceable units, seeds, coverage and missingness; measured versus simulated evidence distinguished. |
| U09 | Proposed: competition presentation and scenario management, deferred until owner requests it. | Repeatable demonstrations, explicit simulation labels, no fabricated outcomes or claims. |

### Execution instructions for Antigravity
1. Work in the existing local checkout on mesh-core only. Read AGENTS.md, STATE.md and applicable PROJECT/ARCHITECTURE sections. Verify HEAD and working tree; preserve owner changes. Never force-push or modify main.
2. Start with U01 and owner-reported PC defects. Inspect affected production owners, make localized changes and review the diff. Continue U02–U03 only for independently identifiable defects/refinements within approved scope; do not manufacture defects or redesign the UI. Keep each package coherent.
3. Follow AGENTS.md: no routine tests, builds, browser runs or CI monitoring; owner performs PC acceptance. Do not claim runtime verification. Preserve all pending checks, existing tests and safety contracts. Stop for missing evidence, unexpected HEAD movement, major design decisions or new scope.
4. Keep candidate 0_0_1 for corrections until explicit owner PASS; no baseline promotion. Update STATE with completed source work, exact remaining checks and blockers. Commit and push coherent changes after verifying remote HEAD; report SHA and concise pull/run instructions.
5. Stop at the U04 approval gate. U04–U09 are roadmap proposals, not implementation authorization. No new dependencies, physical actuation, or public-road integration without explicit approval.


## HP13 — Right-side junction information card (approved 2026-12-24)
Priority: immediate presentation improvement before U04. U04–U09 remain deferred; do not implement adaptive logic. Extend the existing Home right-side selected-junction information card, not a new dashboard or duplicate panel.

- HP13.01: Compact graphical vehicle signal (red/amber/green) and pedestrian signal (red standing figure/green walking figure), with readable text labels. Reuse existing phase/aspect mapping and presentation helpers; represent clearance and all-red accurately, including flashing only if supported by the authoritative aspect contract. Do not infer permission from a requested phase.
- HP13.02: Show selected junction ID, source, connection/freshness, effective phase, vehicle/pedestrian counts, crossing occupancy and actual control policy where known. Show phase remaining time and progress only if authoritative effective-phase timing is available; otherwise omit or mark unavailable. Never derive a misleading countdown from absolute cycle time or UI ticks.
- HP13.03: Bind to the same selected-junction snapshot/summary used by Home and 3D. Support J01–J05; switch immediately without leaking previous junction values. Stale, invalid or unavailable observations must explicitly invalidate live indications, counts and occupancy; never show a false green or clear crossing. Preserve critical warnings regardless of selection.
- HP13.04: Preserve existing card expansion, detail navigation, city framing, pan/zoom, 3D lifecycle and responsive layout. Use compact side-by-side signal graphics above phase/timing and counts, then concise status rows. Keep existing theme, accessible text and restrained styling. No new dependencies, polling loops or duplicate state owners; reuse existing refresh and unchanged-update suppression.
- HP13.05: Inspect mesh/home_page.py, mesh/obs_provider.py, mesh/model_assets.py and relevant signal/summary presentation contracts before editing. Keep changes presentation-only; do not modify controller, phase timings, simulator behavior, command validation, leases, AI or safety interlocks. If an authoritative field is missing, omit/mark unavailable and report the limitation rather than inventing a producer.

Acceptance (owner PC): select each of five junctions; compare card aspects and effective phase against city/3D across green, amber, all-red, walk and clearance; verify source switching, stale/missing data, occupancy, counts, timing availability, compact layout, warnings and existing interactions. No routine AI tests/builds/browser runs per AGENTS. Candidate 0_0_1 remains unaccepted. Antigravity implements HP13 now, updates STATE, commits/pushes to mesh-core and stops for owner validation; no U04 implementation.


## HP14 — Context-sensitive junction information cards (approved 2026-12-24)
Combined HP13–HP14 presentation milestone. HP13 is already reported implemented in source at the starting HEAD e010a56; preserve and reuse that implementation, correcting only integration defects. HP14 is the active extension and supersedes HP13's standalone stopping point. U04–U09 remain deferred.

- HP14.01 Overview: show compact summary cards for J01–J05 with ID, connection/freshness, counts and effective phase. Preserve existing selection and navigation. Do not display five expanded detail panels.
- HP14.02 Focus: when the existing zoom/LOD state enters a supported focused junction's detailed 3D view, hide every other junction information card (including floating/overlay cards). Show only the focused junction's expanded right-side HP13 card. Use the existing authoritative focus/LOD state and hysteresis, not a second zoom threshold. Selection alone outside detailed mode must not hide overview cards.
- HP14.03 Detail: show HP13 graphical vehicle/pedestrian aspects, effective phase, available authoritative countdown/progress, counts, crossing occupancy, actual policy, source and freshness. Add direction-specific vehicle counts, waiting/crossing pedestrian breakdown and current decision explanation only where existing qualified data supports them for the selected junction. Do not reuse J01 controller decisions for J02–J05, infer waiting from total counts, or invent timing. Omit or explicitly mark unavailable unsupported fields.
- HP14.04 Transitions: switching focused junction replaces content immediately and clears previous source values; zooming out/LOD exit or reset restores all compact overview cards. Preserve pan/zoom, selection, navigation, responsive layout, and existing 3D disposal/re-entry. Keep critical warnings accessible even for hidden junctions; hiding cards must not pause worlds or alter control. Reuse existing refresh owners and suppress unnecessary hidden-card rendering.
- HP14.05 Implementation: inspect current HP13 changes, mesh/home_page.py, mesh/city_gestures.js and relevant observation/presentation helpers. Extend the existing card and focus lifecycle; no duplicate dashboard, new polling, dependencies, controller or simulation changes. Preserve stale-data safeguards and accurate signal semantics.

Combined acceptance (owner PC): verify five compact cards in overview; exactly one expanded card in focused 3D for each J01–J05; immediate content replacement on switching; restore all cards on zoom out/reset; no flicker at LOD threshold, no stale cross-junction values, no fabricated detail, consistent signal aspects/counts, persistent critical warnings, background worlds continuing and responsive layout. Retain all HP13 acceptance checks. Antigravity implements HP14 and integrates HP13 as one milestone, updates STATE, commits/pushes to mesh-core and stops for owner PC validation. No routine AI tests/builds/browser runs; candidate 0_0_1 remains unaccepted.


## HP15 — Seven-junction city expansion (implemented in source)
Expanded the city from five to seven independent operational simulated crossings (`J01–J07`):
- Added `J06` (`West Outer Crossing`, `x=-84.0, y=0.0`, `seed=6`) and `J07` (`East Outer Crossing`, `x=84.0, y=0.0`, `seed=7`) in `mesh/sim_backend.py` and `mesh/city_config.py`, preserving `J01–J05` configurations and J01-only external controller scope.
- Expanded `CityLayoutConfig` footprint by ~30% (`312 × 234`, `zoom_min=0.55`) and extended outer perimeter roads and deterministic low/mid-rise decorative buildings.
- Home, Observation, and Settings derive junction lists dynamically from `DEFAULT_CITY_LAYOUT` and `get_simulation_services()`, so all seven junctions have independent headless simulations, observations, controls, and HP13–HP14 card behavior (seven compact cards in overview; one expanded focused card in 3D view).
- No adaptive control, cooperative control, or new dependencies added. Candidate `0_0_1` remains unaccepted pending owner PC validation.
