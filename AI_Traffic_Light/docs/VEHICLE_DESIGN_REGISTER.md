# M.E.S.H. low-poly vehicle design register

**Design authority, 15 December 2026.** Owner authorized consolidation and delegated remaining design choices. This document is the single vehicle appearance specification, not a release, detector class contract or implementation claim. The existing 0_6_5 renderer is unchanged. Source of actual runtime behavior: [vehicleMeshes.ts](../apps/pc-studio/frontend/src/components/vehicleMeshes.ts) and [vehicleMotion.ts](../apps/pc-studio/frontend/src/components/vehicleMotion.ts).

## 1. Status and reference files

| Class | ID | Design status | Reference |
| --- | --- | --- | --- |
| Hatchback | LP-H01-R2 | Owner-approved master visual reference | [Original standalone viewer](vehicle-design/LP-H01-R2.html) |
| Urban SUV | LP-U01 | SU01–SU05 owner-approved; recovered SU06 prototype, final acceptance not confirmed | [Original standalone viewer](vehicle-design/LP-U01.html) |
| Modern urban sedan | LP-S01 | SD01–SD05 owner-approved; SD06 delegated; new SD07 concept; SD08 pending | [Fleet concept viewer](vehicle-design/FLEET_CONCEPTS.html) |
| Urban passenger van | LP-V01 | Delegated concept | Fleet concept viewer |
| Light goods vehicle | LP-LG01 | Delegated concept | Fleet concept viewer |
| Rigid three-axle truck | LP-T01 | Delegated concept | Fleet concept viewer |
| Single-deck city bus | LP-B01 | Delegated concept | Fleet concept viewer |
| Double-decker city bus | LP-DB01 | Delegated concept | Fleet concept viewer |

Download the HTML sources and open locally for inspection. They contain original procedural geometry and a dependency-free software depth-buffer renderer, not app code. No generated screenshots or runtime data committed. The earlier sedan artifact used length 218, width 82, height 65, wheelbase 138, diameter 30 and vertical rear lights; it conflicts with later SD02–SD05 and is superseded, not an approved reference. The separate [concept parameters](vehicle-design/CONCEPT_SPECS.json) make delegated decisions explicit.

## 2. Shared construction standard (VS01–VS12)

Front +X, up +Y, lateral Z, ground y=0; model units, not calibrated metres or camera pixels. Build class-specific silhouettes, not stretched identical cars. Symmetric faceted shells and integrated wheel-arch openings, dark enclosed liners, steering swept-envelope clearance, integrated opaque glazing with body-coloured pillars, bevelled black bumpers and recessed grilles, coherent lamp returns, thin aligned door seams, no mirrors or handles unless authorized. Use flat shading, shared reusable geometries/materials where ownership permits, solid colours, roughness 1.00, metalness 0.00; no interior, texture maps, third-party assets, or unnecessary overlapping faces. Palette (Colourful urban): #E8E8E5, #E5B440, #B74343, #3679B2, #477B5D, #B56636, #7868A1. Window #46606B (40% visual darkness, not calibrated transmittance), tyre #292F34, hub #BCC5CA, trim #394249, headlight #E6E6CF, tail #A62E30. Brake/day/night appearance presentation only. Auto-fit camera and inspect both sides, ends, quarters, top and underside. Verify counts, dimensions, topology, clearance and rendering before acceptance. Preserve observation-owned motion, lifecycle, class/detection semantics and controller safety; do not infer real steering, emergency identity or priority from decorative visuals.

## 3. Owner decisions: hatchback

LP01 A simple utility low-poly; LP02 B2 classic hatchback, L200 W80 H65, belt38, cabin27, cabin base127 (x -82 to +45), roof x -59 to +15, bonnet55, wheelbase128, axles +/-64. LP03 30-unit 12-sided wheels, faceted B arches, hub62% (18.6), clearance2.5 (arch diameter35). LP04 B two-panel glazing, body-coloured 3-unit pillar, darkness40%. LP05 front B angular, rear B vertical, black bumpers and simple plates. LP06 D no mirrors, no handles, thin seams, black sill. LP07 A flat matte, B palette. LP08 integrated review, owner accepted R2 as master.
R01 enclosed wells; R02 bevel front/recess grille; R03 connected rear lamps; R04 aligned door outlines; R05 fit camera/inspect integrity; R06 widen front liner (25 to 17 from centre), local chassis narrowing; R07 repair shared junctions; R08 remove redundant wheel caps. Prior standalone results as reported: R1 710 triangles, R2 796 (<800), 972 discrete wheel poses (2 wheels x 81 angles -40..40 x 6 roll phases), zero detected intersections, 152 unmatched edges (266 before), no detected non-manifold/duplicate/degenerate triangles. Neutral appearance compared in eight views. These are historical prototype results, not freshly executed here, not proof of watertightness or continuous clearance or production acceptance.

## 4. Owner decisions: SUV

Urban SUV LP-U01; recovered prototype body L232 W92, belt49, roof83, raised utility rails total89, cabin34, cabin base x -99 to +59 (158), roof -70 to +27 (97), bonnet57, axles +/-73 (wheelbase146), underside12. These dimensions are recovered from SU02-labelled source, not an independently recovered approval transcript. Three-panel glazing, body-coloured 4.5-unit internal pillars recovered from mesh; 40% darkness family target (prototype uses #3E575F). SU03 explicitly approved 36-unit diameter, 12 sides, faceted B, 62% hubs, clearance2.5, protective cladding. SU04 D split-level headlights, D full-width tails, B wide lower grille, A bevelled black bumper, simplified plates, connected lamps/recess. SU05 D no mirrors, no handles, thin seams, raised rails C (height89), black lower sill and cladding; flat matte, Colourful urban. SU06 target <900. Recovered prototype 886 triangles; local recheck in consolidation returned finite coordinates, zero duplicate/degenerate, 1,387 camera checks with zero clipping, no reported browser errors. Steering/topology and final owner acceptance outstanding. Do not replace confirmed user decisions with earlier illustrative comparison dimensions.

## 5. Owner decisions: sedan

SD01 B modern urban three-box silhouette. SD02 L226 W84 H64 belt38 cabin26 wheelbase145 bonnet60.5 boot40.5 cabin base125, x -72.5 to +52.5, roof -42.5 to +14.5 (57), axles +/-72.5. SD03 diameter32, 12 sides, B faceted, hub69% (22.08), clearance2.5 (arch diameter37), no protective cladding. SD04 B two-panel, body pillars4.5, darkness40%. SD05 C slim horizontal headlights, D full-width tails, B wide lower grille, A bevelled black bumper, simple plates, integrated lamps/recess. SD06 delegated: D no mirrors, no handles, thin seams, black lower sill, A solid body roof, A flat matte with approved palette; no accessory height change. Target <800. SD07 new standalone concept is not owner-approved geometry; SD08 acceptance pending. The new neutral concept uses the exact approved envelope/axle/cabin dimensions. Lamp returns are small surface overlays and need final integration review; nominal body width excludes small wheel protrusions.

## 6. Remaining delegated class designs

Model dimensions are design choices, not external measured vehicle data. Keep common style and distinguish silhouettes at road-camera scale. Longer buses/trucks use proportionate relative dimensions rather than the earlier illustrative roadmap lengths; calibrate to actual observation footprints only in an authorized implementation.

| ID | L x W x H | Axle X positions | Diameter / hub / nominal arch clearance | Style | Strict triangle target |
| --- | --- | --- | --- | --- | --- |
| LP-V01 | 252 x 94 x 105 | -80, 80 | 34 / 62% / 2.5 | Urban passenger van | <900 |
| LP-LG01 | 296 x 99 x 120 | -91, 94 | 36 / 57.99999999999999% / 2.5 | Light goods vehicle | <950 |
| LP-T01 | 410 x 122 x 155 | -151, -94, 139 | 44 / 55.00000000000001% / 3 | Rigid three-axle truck | <1200 |
| LP-B01 | 560 x 124 x 164 | -165, 177 | 44 / 60% / 3 | Single-deck city bus | <1200 |
| LP-DB01 | 600 x 125 x 218 | -201, -144, 201 | 44 / 60% / 3 | Double-decker city bus | <1500 |

Van: one-box passenger body, short sloping front, four side glazing panels, rectangular sliding-door seams, vertical rear lamps. Light goods: cab-over single-panel cab and distinct enclosed pale cargo box; two axles, horizontal tail lamps. Truck: rigid cab-over (not articulated), tall enclosed cargo module, front axle and tandem rear axles, horizontal lamps, no invented trailer dynamics. Bus: long single-deck body, eight side window bays, simple lower door seams, black lower sill, vertical tails. Double-decker: two rows of nine side glazing bays, body-coloured interdeck belt, front axle and tandem rear axles; low-floor appearance, no transparent interior or functional doors. All use 12-sided wheels, class-specific hub ratio, faceted arch liners, no mirrors/handles, solid roof, slim front lamps, plain plates and recessed lower grille. No external brands, text liveries or real emergency identifiers. Door seams are presentation; actual passenger boarding/doors not implemented. Tandem axles use single visual tyres per side, not simulated dual-tyre physics.

Taxi, police, ambulance and fire-response visual variants may reuse sedan/SUV/van/truck base silhouettes with distinct non-branded colour bands and small roof markers only after separate classification/role mapping approval. Emergency identity and priority require independently verified fresh observations; a colour or light is never authoritative. Motorcycles and articulated vehicles are outside the agreed eight-class scope; add only if demand/class contracts justify them.

## 7. Executed checks on new concept meshes (this consolidation)

The offline JavaScript generator used by FLEET_CONCEPTS.html was executed for each neutral model. Scene floor and 24-triangle ground shadow excluded. Bounds calculated on generated model vertices. Degenerate means cross-product magnitude below 1e-8; duplicate comparison sorts quantized vertex triples (1e-6). 703 projection orientations per model (azimuth -180..180 by 10, elevation 0..90 by 5) checked automatic fit at default zoom. This is a mathematical framing check, not a screenshot or live browser test. No actual raster renders or browser smoke were executed for these new concepts.

| ID | Triangles | Budget | Actual bounds extent (X,Y,Z) | Nonfinite / degenerate / duplicate | Clipped |
| --- | ---: | ---: | --- | --- | ---: |
| LP-S01 | 708 | <800 | 226.07, 64.00, 85.00 | 0 / 0 / 0 | 0/703 |
| LP-V01 | 734 | <900 | 252.07, 105.00, 95.00 | 0 / 0 / 0 | 0/703 |
| LP-LG01 | 726 | <950 | 296.07, 120.00, 100.00 | 0 / 0 / 0 | 0/703 |
| LP-T01 | 1004 | <1200 | 410.07, 155.00, 123.00 | 0 / 0 / 0 | 0/703 |
| LP-B01 | 766 | <1200 | 560.07, 164.00, 125.00 | 0 / 0 / 0 | 0/703 |
| LP-DB01 | 1156 | <1500 | 600.07, 218.00, 126.00 | 0 / 0 / 0 | 0/703 |

New prototypes use neutral wheel positions, not LP-H01-R2's tested steering construction; the enlarged interior is a starting point only. No swept intersection/topology/watertightness tests, production browser/WebGL tests, visual owner acceptance or performance results claimed. Body end lamps/plate offsets and tyre protrusions slightly enlarge bounding boxes. Preliminary shell/decorative T-junctions and cargo/deck interfaces require topology review. A default camera fit check does not prove the appearance is correct.

## 8. Implementation and acceptance gates

1. Keep this design register the source for visual decisions. Before runtime changes, inspect current source, ID/class/observation dimensions, synthetic road scale and existing regression ownership. Do not create a second simulation engine.
2. Current renderer maps car/suv/van/bus only, with fallback to car. Hatchback/sedan are proposed deterministic visual variants of the existing car class, not new detector labels. Van can use existing van, SUV existing suv, buses existing bus (single/double only when authoritative geometry/class metadata supports it). Goods/truck and emergency mappings require explicit data-contract and scope review, not arbitrary detector relabeling. Stable ID/signature and interpolation/lifecycle contracts must remain intact.
3. Validate nominal body and accessory bounds; wheel opening and swept triangle clearance (front axle, -40 to +40 by 1 degree and wheel roll phases, plus continuous-motion safety if needed); topology, consistent winding, nonfinite/degenerate/duplicate/nonmanifold checks and classify unmatched edges; no unintended holes or Z-fighting. Inspect rendered eight angles + underside, all seven colours, day/night and braking. Retain actual negative findings, images and exact model revision.
4. Reuse Three.js shared geometries/materials within existing ownership/disposal model; keep per-observation dimensions and transforms coherent, map model length to authoritative observation footprint rather than imposing these abstract lengths on the road. Preserve mirrored cameras, ground contact, reset/ID reuse/source switch/pause/resume, no extrapolation, editor fallback and signal/controller boundaries.
5. Run focused deterministic regressions and actual browser screenshots, test context loss, disposal and multiple densities, compare frame time/memory and draw calls to current baseline on same workload/hardware; do not claim improved performance from triangle count alone. Native renderer, Windows and owner acceptance remain required. No physical signal actuation. Follow [AGENTS](../AGENTS.md), [roadmap](ROADMAP.md) and [simulator migration gates](SIMULATOR_MIGRATION_GATES.md). No release change until explicitly authorized.

**Recorded 15 December 2026; documentation and offline design source only.**
