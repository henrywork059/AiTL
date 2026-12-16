# 0_6_10 — TL-01-R1 traffic light integration

Candidate `0_6_10`; previous version `0_6_9`; passed baseline `0_6_5`; owner PASS pending. Main only.

Starting main HEAD `073c6c7eb53572c1b22ea5a5fd4bdf1aa6dd1a3b`. Recovered approved TL-01-R1 design archive and procedural Three.js factory from historical commit `f9ec1ef75483becac0a9142aa17ff6e60b724735` without merging or modifying its branch. Previous exact standard CI [49679043452](https://github.com/henrywork059/AiTL/actions/runs/49679043452) and renderer CI [49679043355](https://github.com/henrywork059/AiTL/actions/runs/49679043355) passed; not evidence for this new revision.

Replace two simplified signal proxies in RoadRenderer only. Preserve all eight vehicle geometry assets, renderer-owned pool, movement and observation APIs. Retain the approved nominal model dimensions/visors/symbols, source transform and original visual anchor positions; scale using the historical implementation's pedestrian visual ratio. Independent aspects use the existing phase indications; no observed scene or conflicting observations are dark, not a grant. No new dependencies, controller changes or actuation. Native shadow does not publish a signal object, and native placement is not qualified; no fabricated signal state/placement. SUMO runtime issue separate; user reported all five packages installed at 1.28.0.

Added real Three.js test cases to existing frontend test for geometry, ground anchor, one lit aspect, dark unknown, disposal and source wiring; source-level checks performed before commit. Actual compiler, WebGL and Windows acceptance pending; no local runtime available in connector environment.

## Acceptance

1. Run the normal update/launch with -SkipTests. Open the ordinary Three.js Camera A preview; confirm vehicle red/amber/green lamps, pedestrian red standing/green walking symbols, visors and tactile button. Check camera A/B/C/D orientation and phase changes. Existing camera geometry and vehicle library must remain intact.
2. Check missing/conflicting scene signals do not show permissive lamps. Editor/overlay compatibility unchanged. Native shadow lacks signal metadata; native evaluation lacks qualified signal placement; no invented signal heads or states there. Separate runtime diagnostic remains open.
3. Exact CI and manual visual acceptance pending; no physical actuation or owner PASS.
