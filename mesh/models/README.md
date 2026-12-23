# Junction presentation models

Derived from owner-approved legacy designs in `main` commit `1fbbe8f12f8e88781e5e5eca76529cdd690182a7`. The six self-contained glTF files are served locally. No new runtime dependencies, external URLs or control logic.

- LP-H01-R3 (1,462 triangles), LP-S01-R1 (1,940), LP-U01-R1 (2,890): original colored faces from `AI_Traffic_Light/docs/vehicle-design/approved-passenger-fleet/<id>/<id>.json`. Normalize source X length, Z width and Y height independently, center horizontal bounds, ground Y at zero, retain face colors and compute flat normals. Core scales to each observation footprint; stable ID modulo selects the appearance only.
- TL-01-R1 vehicle and pedestrian housings: equivalent static geometry from `AI_Traffic_Light/apps/pc-studio/frontend/src/components/signalMeshes.ts` and `AI_Traffic_Light/docs/design_assets/TL-01-R1/build.py`. Metric Y-up, +Z forward. Live circular aspects and pedestrian figure strokes use the source dimensions in model_assets.py; current effective phase is the sole color input.
- Pedestrian: port of `pedestrianMeshes.ts` neutral-pose box/sphere figure, normalized to observation dimensions. Walking gait is deferred.

These are presentation assets, not collision, measurement or installation geometry. glTF embedded buffers contain flat triangle positions, normals and linear vertex colors. Source commit and original bounds are embedded in asset metadata. Missing files fall back to procedural primitives. PC load/orientation/phase/lifecycle checks remain pending.

- MD-01-pole: owner-supplied pole-mounted M.E.S.H. device concept, 52 meshes; matching self-contained `MD-01-pole.gltf` (Core renderer format) and `MD-01-pole.glb` (interchange), with `MD-01-pole-preview.html` for interactive inspection. Metric Y-up, +Z road-facing. Shared focused 3D renderer places two devices beside vehicle signals per junction, facing the crossing; owner visual acceptance is pending. Not installation or sensing evidence.
