# Core state
Branch: mesh-core
Candidate: 0_0_1 (owner PC validation pending)
Previous: 0_0_0
Accepted baseline: none

## Current status
C01–C08, RM01–RM07 and HP01–HP12 implemented in source; five independent headless worlds. Home/Observation share sources and status; Settings controls J01–J05; Control, HTTP selection and safe recovery target J01. Camera AI deferred. Home uses cached static SVG, batched changed-frame updates, per-object depth ordering, height-derived directional ground shadows (315° azimuth, 55° elevation) and on-demand 3D. Reused TL-01-R1, three approved passenger and three commercial designs, legacy pedestrian (gait deferred), procedural fallback, six body-only paint variants with bounded glTF cache and mixed-length spacing. Efficiency cleanup: hoisted `DEFAULT_GEOMETRY` import and reused `_LOCAL_OBS_PROVIDER` in `mesh/obs_provider.py`. Completed details: PROJECT and Git history.

## Next action and validation
Owner PC validation; no PASS. Correct reported defects in the same candidate. See AGENTS for AI validation policy.
Stop-line comparison now uses footprint-adjusted center coordinates with numerical tolerance; regression added, not executed.
Pending PC checks:
- C01–C08/Windows, standalone POST /command, leases, interlocks, occupancy; both-direction red/green stop-line compliance.
- RM01–RM07 road, model loading, commercial fleet orientation/livery, mixed-length queues, dimensions, signal aspects, shared city/3D passenger paint, representative commercial colours and six schematic vehicle silhouettes.
- Headless startup, 3D lifecycle and source switching/stale clearing; J01–J05 independence, navigation, settings/seed reset and legacy redirect.
- City framing, grounded building and vehicle contact shadows, scenery, labels, markings, per-object occlusion/traffic continuity, selection brackets and highlighted ID, clickable junction labels and click stability within 4 px, wheel/left-drag pan and cursor release/right-drag 3D rotation/LOD/reset and responsive cards; 5 Hz city traffic refresh independent of card cadence, cached approach geometry (E01), shared per-cycle observation summaries (E02), incremental entity SVG updates and source resets (E03), cached projected bounds and stable heap depth ordering (E04), hidden-tab timer suspension and fresh resume (E05), shared demand-driven HTTP presentation polling with failure/source invalidation (E06), batched updates, page-local unchanged control suppression (E07) and UI snapshot reuse. E01–E07 implemented; owner PC validation pending.
No physical actuation without separate safety validation and explicit authorization; no public-road actuation.
