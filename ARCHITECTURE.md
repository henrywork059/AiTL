# M.E.S.H. Core — architecture

Status: unselected. No production architecture or dependency is approved yet.

## Design constraints
- Small, cohesive modules with one owner per responsibility.
- Explicit contracts and failure behavior; localize changes.
- Minimal dependencies and no speculative infrastructure.
- Keep safety-critical decisions distinguishable from presentation and observation inputs.
- Preserve privacy and data integrity; use safe fallback for unavailable observations.
- Make focused deterministic validation practical.

## Module map
No modules implemented. Add entries only when approved and implemented, with path, responsibility, interface and nearest test.

## Technical decisions
No stack, database, renderer, framework or hardware protocol selected. Legacy choices are reference only. Record approved decisions here once; avoid separate decision logs unless necessary.
