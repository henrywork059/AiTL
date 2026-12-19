# Core state
Branch: mesh-core
Candidate: 0_0_1 (owner PC validation pending)
Previous: 0_0_0
Accepted baseline: none

## Current status
C01–C08, RM01–RM07 and HP01–HP12 implemented in source. Five independent headless worlds; Home and Observation share junction links, status formatting and sources. Live schematic traffic with per-object isometric depth ordering and ground-only shadows, on-demand 3D, single card scheduler, UI-only snapshot reuse and unchanged-frame suppression. Settings controls all five worlds; Control, HTTP selection and safe recovery target J01. Camera AI deferred. Junction views use TL-01-R1, three approved passenger designs and the legacy pedestrian figure, with missing-file procedural fallback; gait deferred. Legacy minibus, light goods van and double-decker assets restored; deterministic illustrative fleet dimensions and mixed-length queue spacing. Six stable body-only paint variants use bounded cached glTF responses without duplicating stored meshes.

## Next action and validation
Owner PC validation; no PASS. Correct reported defects in the same candidate. See AGENTS for AI validation policy.
Stop-line comparison now uses footprint-adjusted center coordinates with numerical tolerance; regression added, not executed.
Pending checks: per-object vehicle/pedestrian/signal/building occlusion across junctions (including commercial traffic and stale-frame clearing), crossing label visibility and road intersection markings; expanded city framing and outer scenery; selected crossing outline and single-click selection; commercial model orientation, livery, mixed-length queues and signal compliance; vehicle paint and unchanged trim; red/green stop-line compliance in both directions; C01–C08/Windows/standalone POST /command, leases/interlocks/occupancy; RM01–RM07 road, local model loading, orientation, dimensions, signal aspects; headless startup and 3D lifecycle, source switching and stale clearing, map depth/traffic continuity, gesture zoom/pan/LOD/reset, card scheduling and UI snapshot reuse, J01–J05 navigation and responsive cards, legacy redirect, independent settings/seed reset.
No physical actuation without separate safety validation and explicit authorization; no public-road actuation.
