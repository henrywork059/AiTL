# M.E.S.H. — approved passenger vehicle design archive

Owner visual approval recorded 17 December 2026. Design assets only; no runtime integration, release bump or passed baseline promotion.

| Vehicle | Model | Revision | Triangles |
|---|---|---|---:|
| Volkswagen ID. Polo | [LP-H01-R3](LP-H01-R3/LP-H01-R3.json) | B-LP | 1,462 |
| Tesla Model Y Juniper | [LP-U01-R1](LP-U01-R1/LP-U01-R1.json) | E-LP | 2,890 |
| Tesla Model 3 Highland | [LP-S01-R1](LP-S01-R1/LP-S01-R1.json) | F-LP | 1,940 |
| Total | | | 6,292 |

Download [MESH_fleet_viewer.html](MESH_fleet_viewer.html) and open in a browser. It embeds the exact approved indexed meshes; no dependency or network request is required. Shared scale 50 design units/m, front +X, up +Y, left +Z. Drag to orbit, select an individual vehicle, use the eight view presets, paint, zoom or wireframe.

The three canonical JSON files and the standalone viewer are byte-identical to the approved review artifacts, verified by Git blob hashes before publication. [Manifest](manifest.json) records original SHA-256 hashes and source archive hashes. [Viewer validation](viewer_validation.json) records 24 previously executed model-view checks and interaction tests in Chromium (direct page HTML loading because local-file navigation was restricted). Not new runtime or Windows qualification. Original standalone archive packages including OBJ/MTL and generators remain in the owner review package; canonical editable indexed geometry is committed here.

Hatchback and SUV have 366 and 472 unmatched edges, respectively; sedan has seven individually watertight components and zero unmatched edges. No certified collision geometry, full component-intersection testing, swept steering qualification, or simulator performance claim. No physical actuation. The existing runtime fleet remains the source of actual simulator behavior.
