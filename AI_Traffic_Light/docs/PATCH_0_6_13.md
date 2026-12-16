# 0_6_13 — Six-model fleet consolidation

Candidate 0_6_13; previous 0_6_12; passed baseline 0_6_5; owner PASS pending. Base main 9e7ef992f1c4083ad04986fa38d765c6a2f7ee6f.

## Scope
Retire LP-B01 and LP-T01 from active export and shared visual factory; preserve historical geometry and Git history. Generic bus and explicit historical single-decker labels select LP-DB01-R1. Truck/hgv/heavy_goods_vehicle labels select LP-LG01-R1 as a presentation-only surrogate; the original observation type, authoritative dimensions, movement, priority and control are unchanged. No new vehicle producer, class, or physical output.

## Previous failure
Exact 0_6_12 renderer run 49685280099 failed TypeScript TS2322 at trials/nativeRendererTrial.ts line 14: double_decker_bus is outside the native car/suv/van/bus union. Use bus in the fixture without broadening the API contract. The preceding pure geometry/motion regressions passed; browser and build were skipped. PC Studio CI 49685280242 was in progress during audit.

## Checks
- Parsed exact checked-in asset module, preserved each retained record, verified six IDs and total 5,716 triangles.
- Actual exporter regenerated six exact retained assets.
- Executed extracted selector over 100 IDs and aliases.
- Updated existing geometry/pool disposal, deterministic variants, alias and fleet browser regressions; native fixture now uses valid label. Full dependency-backed TypeScript, Three.js, build, browser and Windows tests not executed in connector environment; exact CI pending.

## Acceptance
Review six retained meshes and seven appearances (including minibus red/green), all angles including underside, proportions and topology. No new geometry edits or visual acceptance claimed. Confirm both renderers use R1 for generic bus, visual fallback for legacy labels, dimensions, movement and safe fallback. No baseline promotion without owner PASS.
