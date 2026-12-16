# 0_6_12 — Hong Kong double-decker R1 integration

Candidate `0_6_12`; previous `0_6_11`; passed baseline `0_6_5`; owner PASS pending. Starting main HEAD `e0dc19c88920696fb1912d7e1028852144289b80`. This candidate replaces the old double-decker geometry only.

## Implementation
- Frozen exact [LP-DB01-R1 JSON](vehicle-design/LP-DB01-R1.json) and [standalone reference viewer](vehicle-design/LP-DB01-R1-viewer.html). The exporter validates and encodes the source into the existing generated TypeScript module; no runtime external request or dependency.
- LP-DB01-R1 (1,494 triangles) replaces LP-DB01 (1,156) in explicit double-decker and generic bus variant mapping. Preserve stable ID selection, seven other assets, observation dimensions, front-anchor handling, material sharing/disposal, motion, classification, safety and fallback. LP-B01/LP-T01 pending deletion, not removed.
- Reference dimensions 12 × 2.55 × 4.4 m; nominal design units, not calibration. Visible bounds including mirrors are 600.27 × 148 × 220 design units. Red source paint faces are tintable; other colours fixed. Not collision-certified.

## Executed checks
- Exact JSON length 134532 and FNV-1a 805576389 matched local original. Regenerated baseline eight assets from exact Git design HTML, confirmed exact prior module. Regenerated candidate twice; all seven unaffected asset records byte-identical. Checked finite coordinates, nondegenerate and nonduplicate triangles, 1,494 faces, ground and extent, 392 tintable faces.
- Offline selector regression: both generic bus variants remain deterministic, explicit double-decker maps to R1. Renderer trial count and explicit native fixture updated. Full Three.js/TypeScript/Vite/browser/Windows suite has not been executed in the connector environment; exact candidate CI pending.
- Prior 0_6_11 CI passed (49680839579, 49680839586); not candidate evidence. Previous design review reported 534 unmatched edges; topology, swept steering and performance qualification remain open.

## Acceptance
Run normal Windows runner, verify both renderers show the new bus with correct dimensions and stable movement, existing single-deck selection and all other assets preserved, then confirm PASS. No physical actuation, baseline promotion or native production migration.
