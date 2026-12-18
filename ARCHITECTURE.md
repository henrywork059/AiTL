# M.E.S.H. Core — architecture

## Approved decisions
- R02.01–03: Python + NiceGUI, selective custom JavaScript only when needed; local browser application; modular monolith for M.E.S.H.
- R02.04: runtime memory first, JSON configuration as needed, SQLite history later, CSV exports when required.
- R02.05–06: lightweight 3D using compatible existing assets; built-in NiceGUI scene first, custom rendering only for demonstrated gaps.
- R02.07: independent continuously running headless simulator; path-based movement, seeded scenarios, stable IDs, bounded resources, essential safety and reproducibility. Render and stream visual updates only when actively viewed; reopening does not reset state. Defer nonessential optimizations.
- R02.08: progressive communication; local HTTP/JSON first, other transports only when justified.
- R02.09: exact direct simulated observations, no AI inference or virtual video processing. Physical camera AI design deferred. Shared observation contracts, presentation and control; explicit source identity, no invented confidence.
- R02.10: minimum end-to-end system first.

## Constraints
Local-only network binding initially. Separate simulation state, rendering and control. Independently validate signal requests at simulator boundary; safe transitions and pedestrian clearance, reject stale commands and handle disconnections safely. Keep contracts small and modules cohesive. No speculative dependencies.

## Module map
No production modules implemented yet. Record implemented owners and nearest tests as they are added.
