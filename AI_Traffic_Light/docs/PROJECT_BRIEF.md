# M.E.S.H. — Project Brief

**Multi-intersection Ecosystem for Smart Harmony (路有靈犀)**. AiTL is the legacy code/repository identifier.

## Problem and proposed solution

Fixed or limited-input signal timing may fail to respond to variable pedestrian demand, vehicle queues, unusual incidents and downstream congestion. M.E.S.H. investigates modular camera-based sensing, explainable local traffic-control simulation and advisory cooperation between intersections, with safety and privacy constraints ahead of optimization.

## Current prototype scope

- Windows PC Studio (FastAPI and React/Vite), ESP32-CAM inputs and built-in synthetic camera/simulation.
- Local object detection, region counts, selected-source traffic observations, prototype tracking and analytics; dataset capture, review and training workflows.
- Configurable protected simulated signal logic and deterministic experiments; junction topology and isolated network-policy comparisons.
- Optional Three.js preview and default-off experimental tracking/evidence presentation. Qualification and migration gates remain open.

Multiple saved camera inputs do not establish simultaneous live control at all junctions. Synthetic experiments and software tests do not demonstrate field effectiveness, physical accuracy or deployment readiness. See [function list](PC_STUDIO_FUNCTION_LIST.md), [scope](PROJECT_SCOPE.md) and [current release](START_HERE.md).

## Approved future direction

[WL01–WL12](WORKING_LOGIC.md) and [LC01–LC18](LOGIC_CONFLICT_AUDIT.md) define the planning-only target: balanced priority, hybrid adaptive timing, pedestrian protection, verified emergency priority, conditional class priority, advisory cooperation, prediction, service debt, incident response, graceful degradation, evidence-aware camera fusion and intersection-local tracking. Numerical parameters, implementation and qualification remain subject to the [implementation plan](WORKING_LOGIC_IMPLEMENTATION_PLAN.md) and [roadmap](ROADMAP.md). WL13–WL15 are deferred.

## Safety and evidence

Prototype research, simulation and separately authorized controlled model demonstrations only. No public-road signal actuation or physical-output authorization. Unknown evidence is not clearance. Preserve protected transitions, local conflict checks, privacy, security, research provenance and negative findings. Distinguish measured results, executed simulations, estimates, external literature, proposed functionality and illustrative data.
