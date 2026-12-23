# Core state
Branch: mesh-core | Candidate: 0_0_1 | Previous: 0_0_0 | Accepted baseline: none
Status (implemented in source, not owner-validated): C01–C08, RM01–RM07, HP01–HP16, E01–E07, U01–U03.
Inspected: `mesh/settings_page.py` dynamically binds all `get_simulation_services()` worlds (`J01–J07`).
Next: Antigravity implement approved HP18 per PROJECT.md, starting with installed renderer compatibility gate; then owner PC validation of candidate `0_0_1` including HP13–HP18. HP18 not implemented. U04–U09 deferred pending approval. No PASS.
Seven independent headless worlds (`J01–J07`); Home/Observation share sources/status; Settings `J01–J07`; Control, HTTP selection and safe recovery `J01` only. Camera AI deferred. No physical actuation without separate safety validation and explicit authorization; no public-road actuation.
Completed details: `PROJECT.md` and Git history. Workflow T01–T20 consolidated in `AGENTS.md`, `PROJECT.md`, `ARCHITECTURE.md` and `STATE.md`; T22–T24 active in AGENTS; E08–E09, T21 and structural refactoring T03–T05 deferred until PC acceptance.

## Pending PC acceptance
- HP18.09 after implementation: optical alignment, synchronized dual previews, source/freshness isolation, seven-junction focus lifecycle, responsive cards, bounded rendering and resource disposal. Compatibility gate pending; installed NiceGUI/Three.js versions not verified.
- Verify Hong Kong green minibus cream body and green roof in city and 3D; geometry unchanged.
- Windows/C01–C08; standalone POST /command, leases, interlocks, occupancy, both-direction red/green stop-line compliance (footprint-adjusted center tolerance regression added, not run).
- RM01–RM07 road/model loading; TL-01-R1, three passenger and three commercial models, legacy pedestrian (gait deferred), procedural fallback; commercial orientation/livery, mixed-length spacing/dimensions, signal aspects, six body-only passenger paints/bounded glTF cache, shared city/3D paint, representative commercial colours and six schematic silhouettes.
- Headless startup, on-demand 3D lifecycle, source switching/stale clearing; J01–J05 independence, navigation, settings/seed reset, legacy redirect.
- City framing, scenery, labels/markings, grounded building shadows (315° azimuth/55° elevation), vehicle contact shadows, per-object occlusion/traffic continuity; selection brackets/highlighted ID, clickable labels, 4 px click stability, wheel/left-drag pan, cursor release, right-drag 3D rotation, LOD/reset, responsive cards.
- E01 cached approach geometry/static SVG; E02 shared per-cycle summaries/UI snapshot reuse; E03 incremental entity SVG/source resets/batched updates; E04 cached bounds/stable heap ordering; E05 hidden-tab suspension/fresh resume; E06 demand-driven shared HTTP polling/failure and source invalidation; E07 unchanged control suppression. Verify 5 Hz city refresh independent of card cadence and actual performance.
- MD-01-pole assets published and integrated in shared focused 3D renderer (two per junction, J01–J07); HP17 near-side crossing aim and Position B placement implemented; PC sightline/coverage/orientation/LOD lifecycle acceptance pending; verify no model recreation on observation refresh and disposal on focus exit. Presentation only; no control or camera AI changes.
