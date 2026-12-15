# 0_6_6 — Vehicle model integration candidate

Version `0_6_6`; previous version `0_6_5`; passed baseline `0_6_5`; **candidate — owner PASS pending**. Owner authorized on 15 December 2026. Starting main HEAD `38ea6e40aedbf6b9f38f9aeeecdc1da25175243d`; prior minibus-design CI 49437783873 passed (not evidence for this candidate). Main only; preserve other branches.

## Scope and root cause

The approved/delegated standalone models were committed in docs but both actual WebGL paths still constructed cuboids in vehicleMeshes.ts. Replace that factory with the committed low-poly geometry, not an additional simulator. No backend, controller, detector, observation schema, canonical road coordinate, lifecycle/interpolation, legacy CSS/editor fallback, native opt-in, physical output, research or calibration changes.

## Implementation

- Eight model assets exported deterministically from docs/vehicle-design/LP-H01-R2.html, LP-U01.html and FLEET_CONCEPTS.html; scene floor/shadow omitted. The export records source positions (Float32), fixed material RGB values and tintable face roles. It removes the viewer's baked light multiplier so real Three.js lighting is used. No runtime HTML evaluation, external network/asset requests or new dependencies. The tracked source module is regenerated only by the offline developer exporter; `node trials/exportVehicleAssets.mjs --check` checks exact agreement.
- Shared `VehicleGeometryPool` per renderer, lazily caches at most eight nonindexed BufferGeometries; recomputed flat normals, vertex colors in linear space; one mesh with two contiguous material groups per vehicle. Flat matte MeshStandardMaterial, DoubleSide for the open/detail reference surfaces. Fixed cream body/roof tint distinction for minibus; normal vehicle body tint from observed color. Two per-vehicle materials disposed on retirement, shared geometries disposed on renderer teardown after agents. No steering animation or collision/safety use of the meshes.
- Both RoadRenderer and NativeRoadRenderer call the same factory. Preserve front +X and y=0; normalize full model extent including mirrors/plates to observation length and established lateral footprint. Height follows lateral scale. Native applies its pre-existing length_m/width_m/ppm sizing and front-anchor rules using the returned nominal depth rather than a duplicate depth table. Existing dimensions are presentation metadata, not a new physical calibration.
- Stable FNV-1a-derived ID selection with avalanche mixing. No random selection per frame, source switch or direction; observation class and priority remain unchanged.

| Existing observation type | Visual selection |
| --- | --- |
| car | Stable ID hash: LP-H01-R2 or LP-S01 |
| suv | LP-U01 |
| van | LP-V01-R1, stable ID hash chooses green/red roof |
| bus | Stable ID hash: LP-B01 or LP-DB01 (illustrative deck variant, not a classification) |
| explicit hatchback / sedan / minibus / public_light_bus | Corresponding model |
| explicit light_goods_vehicle / lgv | LP-LG01-R1 |
| explicit truck / heavy_goods_vehicle / hgv | LP-T01 |
| explicit single_decker_bus / double_decker_bus | Corresponding bus |
| unknown | LP-H01-R2 fallback |

The current legacy simulation and native SUMO producers still publish the existing car/suv/van/bus vocabulary. All eight assets are wired into the shared factory; six can appear under those four existing labels. The two goods models require an explicit goods/truck observation or the all-class browser fixture. No misclassification or extra synthetic traffic is injected to force these models to appear. Existing native metadata remains unchanged.

## Model geometry

| Reference | Triangles |
| --- | ---: |
| LP-H01-R2 | 796 |
| LP-U01 | 886 |
| LP-S01 | 708 |
| LP-V01-R1 | 896 |
| LP-LG01-R1 | 936 |
| LP-T01 | 1004 |
| LP-B01 | 766 |
| LP-DB01 | 1156 |

## Verification

**Executed before commit:** regenerated the eight assets twice from the exact GitHub design-source HTML at the starting HEAD and compared the generated module byte-for-byte. Counts 796/886/708/896/936/1004/766/1156; source coordinates checked unchanged before Float32 conversion; decoded all vertices and checked bounds within 0.0001 model units, ground y=0, no nonfinite, degenerate or duplicate triangles, valid fixed/tint roles and exact tint counts. Executed the pure selection/paint functions with their TypeScript annotations removed in a JavaScript harness: all explicit mappings, 40 IDs per generic class, both car/bus variants and both minibus roof colours, movement-independent selection. These checks do not exercise real Three.js or the actual renderer lifecycle.

**Pending:** actual TypeScript compiler, Three.js geometry/material/disposal tests, Vite build, native and full-fleet WebGL smoke/screenshots, Windows runner, manual UI verification and reference-PC performance. Local checkout/dependency install unavailable (no network and no installed Three.js). Standard CI includes the new frontend regression; existing Windows renderer trial is re-targeted to main and updated to exercise the shared factory and all eight meshes in the synthetic rendering fixture. No CI result claimed before publishing.

## Owner acceptance

```powershell
& ".\AI_Traffic_Light\scripts\update_test_run.ps1"
```

1. Run the normal Windows runner from the repository root. Expected label: `0_6_6 Candidate`.
2. Open Camera Sources, select a simulated source and its interactive 3D view. Hide region/detection overlays and choose **Three.js preview**. Verify faceted hatchback/sedan, SUV, minibus and bus shapes, appropriate colour and roof variants. Four generic source labels remain unchanged; individual snapshots need not contain every visual variant. Check A/B/C/D, pause/resume, zoom, top view, ID re-entry, direction and density.
3. With the optional native runtime available, open **Native SUMO preview**, then a detail view; check lengths/widths, front anchors, movement, scene reset, exit and legacy isolation. Native fallback and ordinary legacy CSS view are intentionally unchanged. Do not interpret the visual variants as new detector labels, vehicle roles or priority.
4. Check region editor and detection-overlay fallback; exercise context loss/retry if practical, repeated entry/exit and sustained busy traffic. Inspect screenshots for occlusion, holes and Z-fighting; record frame time/GPU memory/draw calls compared with the 0_6_5 baseline on the same workload. No performance improvement is claimed.
5. Report failures with exact source/renderer, commit SHA and logs. Owner PASS remains required; no baseline promotion or physical signal authorization.

Historical standalone design checks and topology limitations remain in [VEHICLE_DESIGN_REGISTER](VEHICLE_DESIGN_REGISTER.md); they are not runtime tests. No continuous steering, watertightness, hardware, production performance or field qualification claim. All prior safety, detector freeze, holdouts, native migration and physical-output gates preserved.
