# M.E.S.H. simulator design asset register — 17 December 2026

Single navigation index for design assets. This archival update does not alter application code, renderer selection, version or accepted baseline. Use actual source and tests on the relevant branch for runtime status.

| Asset | Revision | Design status / source |
| --- | --- | --- |
| Vehicle traffic signal | TL-01-R1 | Owner-approved; [generator, preview and design record](TL-01-R1/README.md) |
| Pedestrian traffic signal | TL-01-R1 | Owner-approved; same modular signal package |
| Adult pedestrian | HU-01 | Owner-approved; [design record](HU-01/README.md), [original animated GLB generator](HU-01/build.py) |
| Roadside device | MD-01 | Design candidate; [generator and offline viewer](MD-01/README.md) |
| Hatchback | LP-H01-R3 / B-LP | Approved ID. Polo design archive; main runtime retains LP-H01-R2 |
| SUV | LP-U01-R1 / E-LP | Approved Model Y Juniper design archive; main runtime retains LP-U01 |
| Sedan | LP-S01-R1 / F-LP | Approved Model 3 Highland design archive; main runtime retains LP-S01 |
| Minibus | LP-V01-R1 | Red/green variants; same mesh, both liveries in main runtime |
| Light goods box truck | LP-LG01-R1 | Main runtime asset |
| Double-decker bus | LP-DB01-R1 | Main runtime asset |
| Single-deck bus, rigid heavy truck, original double-decker | LP-B01, LP-T01, LP-DB01 | Retired/superseded; archive only |

## Vehicle design archive

[Exact vehicle design subtree](vehicle_snapshot/vehicle-design/) and [original register](vehicle_snapshot/VEHICLE_DESIGN_REGISTER.md) copied from main commit 348bbdc715e11ad891529a97e34ebf87979976fb (candidate 0_7_0, owner PASS pending). The [three approved passenger models](vehicle_snapshot/vehicle-design/approved-passenger-fleet/README.md) have their original JSON geometry, viewer, manifest and validation report. The [six-model runtime geometry snapshot](vehicle_snapshot/vehicleModelAssets.ts), factory and exporter are frozen reference files, not imported from this archive. Historical links in the copied register that refer to app files are interpreted relative to the original main source, not this archive. Earlier designs remain for traceability; do not reactivate them.

## Reproducible original assets

HU-01 and MD-01 original generators and MD-01 original preview template were verified byte-for-byte by Git blob SHA. Original exported GLBs were locally reimported on 17 Dec 2026:

| Export | Mesh parts | Triangles | SHA-256 of original local export |
| --- | ---: | ---: | --- |
| vehicle_signal.glb | 17 | 936 | 4bb466f413b4194ad3588aa941a04b11cd0872cb2c2e76a87ddf6e257c88083d |
| pedestrian_signal.glb | 27 | 1188 | 773c91f477c476d8b79a1e4f80b0c13a212aa4920b8da998da27adea08da00cb |
| HU-01.glb | 26 | 1560 | 2565c53fdc1f810ff5f07b06a24ca8bca65e4e7c9491cc0e98288a19ba704481 |
| MD-01.glb | 49 | 1428 | 9133ea840cd14ecd5d68bdb2765bb637cbf481ee2051f2861a750606e979e409 |

Store editable geometry/generators, not generated GLB binaries. Copy generators to a temporary folder before executing to avoid dirtying the repository. Dependencies observed at validation: numpy 2.3.5, trimesh 4.11.1. HU-01 generator: run python build.py in the copied directory. TL-01-R1 uses --output-dir; MD-01 generates its offline viewer using viewer_template.html. The local original binary hashes record provenance, not a guarantee of identical exports across software versions.

Design approval is not physical or runtime qualification. HU-02–HU-08 remain proposed; no geometry was available for them. The branch contains an earlier 0_6_6 human/signal candidate and pre-existing failed CI; this archive does not repair it or merge main. No real-world signal authority.
