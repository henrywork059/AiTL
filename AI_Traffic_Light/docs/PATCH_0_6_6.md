# 0_6_6 — HU-01 and TL-01-R1 visual integration (development branch)

Candidate on feature/interactive-3d-simulation; previous and passed baseline 0_6_5. The separate main branch already has its own 0_6_6 vehicle candidate; this branch is not a replacement or merge of that candidate.

- HU-01 approved adult model: 26 mesh components, 16 nodes, 1,560 triangles. Reference ring data is checked in as pedestrianHU01.ts; pedestrianMeshes.ts uses it in both existing WebGL renderers. Preserve +X heading, 54 reference-pixel height, existing native scale and observed movement. Gait follows observation-derived swing; ground alignment is local to rig; no independent position advancement. Shared mesh geometry is released after its last visual; per-agent material ownership remains.
- TL-01-R1 approved vehicle and pedestrian signal geometry replaces legacy WebGL RoadRenderer single-lamp boxes; retains existing world anchors and authoritative snapshot red/amber/green decisions. Native renderer has no signal location contract and does not invent signals. CSS/raster fallback remains unchanged. Visual models do not grant any movement permission.
- No changes to vehicle meshes, backend, observation contracts, controller, tracking, physical outputs or saved data.
- Original HU-01 GLB regenerated/reimported locally (26 parts, 16 nodes, 1,560 triangles); actual original TL-01 GLBs reimported (936 and 1,188 triangles). Source-port reference count checked. Runtime typecheck, build, browser and lifecycle acceptance remain pending on exact candidate. Mesh regression supplied; run with installed Three.js dependencies and Node 22.15+ as documented in local testing.

See [HU-01 design](design_assets/HU-01/README.md), [TL-01-R1 design](design_assets/TL-01-R1/README.md) and [local testing](LOCAL_TESTING.md).
