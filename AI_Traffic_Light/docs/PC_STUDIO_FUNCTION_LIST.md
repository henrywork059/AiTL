# PC Studio Function List

This durable catalog describes implemented PC Studio capabilities without owning the current release number. Use root `VERSION` and `START_HERE.md` for candidate state.

## Camera

- private-LAN ESP status/control connection with Connect transferring zero image bytes;
- PC-owned OV2640 settings and target FPS;
- persistent length-prefixed binary TCP JPEG transport from each ESP on port 81;
- fixed 16-byte `ATL1` header carrying JPEG length, sequence and ESP uptime;
- exact fixed-length PC reads with JPEG validation;
- production PSRAM capture path using one framebuffer + `CAMERA_GRAB_LATEST`;
- tuned production sender retaining TCP keepalive / `TCP_NODELAY` / bounded progress and using larger plain application writes while preserving the existing `ATL1` wire contract;
- configured JPEG quality/resolution stay fixed across transport pressure unless the user changes saved settings;
- automatic ESP session recovery after reboot/loss;
- serialized/retried low-rate ESP HTTP control requests;
- reconnect/FPS/sequence-gap/send/RSSI/BSSID/channel telemetry;
- up to the configured maximum persisted ESP camera profiles with IP/FPS/OV2640 settings;
- separate Camera Settings page for adding IP cameras, selecting the live ESP preview, reading selected-source diagnostics, and configuring each camera's saved image/stream settings; Camera Sources retains local simulation controls;
- independent background TCP workers and newest-frame cache per connected ESP;
- one explicitly selected ESP feeds the legacy Dataset Capture / zones / analytics pipeline; Camera AI Preview can independently display any saved streaming camera under V059;
- freshness-guarded switching so stale caches, retired sessions and old-IP frames cannot replace the selected source;
- simulation pause/resume across physical ESP streams;
- backend shutdown disconnects active ESP sessions;
- legacy raw JPEG/PNG upload compatibility;
- browser preview remains the backend MJPEG relay rather than opening additional browser→ESP streams.

Several ESP streams may exist at once, but this is **multi-camera input/session support**, not independent traffic control for every camera. V059 adds one shared detector that processes the newest available frames from saved sources for preview and later assigned-camera class observations used by independent virtual crosswalk controllers.

## Crosswalks

- persist up to 32 named and located crosswalks, with add/edit/delete and a crossing-road diagram;
- optionally assign two distinct saved ESP camera source IDs to opposite pedestrian approaches and inspect camera status;
- edit up to 24 logical counting regions per crosswalk, with one shared display name and separate convex four-vertex polygon coordinates for Side A and Side B (old side-scoped entries remain readable);
- toggle the same one-camera simulation source from Crosswalks or Junction Network; physical camera input follows the shared simulation mode;
- count detector classes per physical region and per selected-source traffic observation; V059 additionally displays background inference per saved camera in Camera AI Preview. Legacy selected-source counting does not perform cross-camera deduplication or physical calibration. Optional experimental tracking has separate explicit calibration and ephemeral same-junction association foundations; neither establishes verified cross-camera identity, physical measurement accuracy or signal-control authority.

## Network — crossing-first monitoring

- Render one crossing box automatically from each saved crosswalk; no separate Network node creation.
- Monitor source assignments and camera connection/stream status; distinguish selected-source overview observations from assigned-camera class observations and virtual crosswalk state.
- Drag crossing boxes and connect numbered edges 1–4 to other crossings, with optional graph positions and links persisted in the existing Crosswalk config.
- Deleting a crossing automatically removes its visual Network links and position.
- Existing junction/source assignment and directed legacy topology tools remain under Advanced junction configuration.

### Retained junction model / advanced configuration

- editable PC Studio page representing installed/model junctions as logical draggable nodes;
- directed lines reuse persisted intersection-network topology links;
- add/remove/rename/enable junctions and edit link travel-time/enabled state;
- assign several saved ESP camera source IDs to one junction;
- one source ID remains exclusive to one junction for unambiguous mapping;
- choose an optional primary source for each junction;
- show four N/E/S/W edge labels on each junction and assign a different saved crosswalk to each edge via the inspector;
- persist/cardinal-edge assignments with existing junction data and warn when a crosswalk definition has been deleted;
- persist logical node positions, source assignments and topology through the existing `config/intersections.json` service;
- show saved ESP reachability/streaming/FPS/error state per junction;
- show current vehicle/pedestrian load, phase/decision and supported event/warning context for the junction resolved from the shared selected source;
- explicitly show unavailable traffic observations for junctions not currently observed by the shared live/simulation pipeline;
- use `GET /api/traffic/network/overview` as a read-only projection rather than creating a parallel controller or camera registry.

The advanced junction overview remains selected-source-qualified. The crossing-first view includes independent virtual crosswalk controller states based on fresh assigned-camera class observations and configured virtual movement interlocks; bounded software-only ambulance evidence is not verified emergency authority. No physical/public-road signal control, independently aggregated live junction flow or verified cross-camera identity/transfer matching is established.

## Camera Diagnostics

The Camera Test page provides a one-button diagnostic for the selected saved ESP. Depending on the flashed diagnostic firmware, one run can measure/control:

- direct `/status` control reachability and latency;
- AiTL camera/stream protocol compatibility and camera readiness;
- RSSI, BSSID and Wi-Fi channel telemetry;
- direct camera transport bypassing the normal PC Studio stream worker;
- direct receiving while control polling runs concurrently;
- normal `RemoteCameraManager` / `RemoteCameraService` managed stream behavior;
- send-failure/deadline telemetry and state restoration;
- architecture/tuning experiments for framebuffer/grab mode, requested FPS, JPEG quality, TCP write size, transfer size and repeatability when the matching diagnostic firmware is flashed.

Diagnostic evidence is comparative prototype evidence. It does not automatically change the production transport or certify camera/network reliability.

## Live AI, zones and traffic

- load a selected/default locally trained detector;
- run inference on the selected camera or built-in simulation frame;
- confidence/class/box/label visibility controls;
- camera-aligned traffic zones and counting lines;
- prototype cross-frame tracking and flow events;
- sampled occupancy and region analytics;
- ranked simulated signal scenarios with protected timing bounds;
- explanation context and decision history/evidence surfaces;
- isolated deterministic single-junction and network simulation experiments with their documented synthetic provenance.

## Dataset and models

- capture selected receiver/simulation frames with metadata;
- review/delete captures and manually draw YOLO labels;
- build a managed train/validation YOLO dataset;
- run local Ultralytics training with convergence telemetry and early stopping;
- discover/load/default/delete local trained-model runs.

Model export remains a later capability unless the current source/contract explicitly implements it.

## Scope boundary

Multiple ESP image streams, Junction Network configuration, simulated network experiments and diagnostic results do **not** imply multiple simultaneous independent live signal controllers, validated detector reliability, ESP-side inference, certified control authority or physical/public-road traffic-signal actuation.

## V059 Global AI

- AI Models: upload local .pt YOLO models, choose one global running model, set default model for explicit load, prevent active deletion, and persist one confidence slider and one 100–2000 ms inference interval slider.
- All available saved streaming ESP and simulation camera frames feed one background AI worker; results remain per-camera and latest-frame-only, without a queue.
- Camera AI Preview: pick any registered camera, show its current frame with detection boxes and class/confidence labels, overlay saved Side A/B regions, and present counts per region/class outside the frame. Viewing a different camera does not alter global source selection.
- Settings UI is removed; persistent backend settings API remains for compatibility.
- Limits: YOLO/Ultralytics must be installed and valid weights activated. Model latency and number of cameras limit throughput. Legacy traffic analytics and the advanced junction overview remain selected-source-qualified. Separate virtual crosswalk controllers consume fresh assigned-camera class counts (Side A/B averages when compatible), not calibrated fusion or role-specific waiting/clearance evidence. Optional tracking remains non-authoritative.

### Optional Three.js road preview

Three.js 0.187.0 (MIT, exact pin) renders canonical 1280×720 synthetic road geometry, crossing, markings, pavements/kerbs, virtual signals and agent meshes (initial coarse proxies were superseded by the vehicle and pedestrian presentation improvements below). SimulationCamera3D retains polling, camera controls and source matching; ThreeRoadView owns WebGL lifecycle and RoadRenderer is shared with the trial. Default CSS rendering is retained; select Three.js preview explicitly for compatible snapshots without visible region/detection overlays. Editor/overlay modes, incompatible or absent snapshots and WebGL failures fall back to legacy. Retry or select Legacy view. No API, coordinate, simulator/controller authority or physical output changes.

### Vehicle presentation

The opt-in Three.js preview uses distinct procedural car, SUV, van and bus meshes with body/cabin proportions, windows, wheels and lights. RoadRenderer retains mesh groups by backend vehicle slot ID and shape signature; removes absent groups and disposes owned materials. VehicleMotion interpolates authoritative observed centers and shortest-angle headings for at most 450 ms, without extrapolation or simulator-clock mutation. Large jumps, backwards straight movement, changed shape, source/density change, clock rollback or a gap over one simulation second reset the affected motion; pause/resume snaps to the authoritative pose. RequestAnimationFrame runs only during active interpolation. The legacy CSS renderer remains default and preserves editing/overlay fallback, camera coordinates and all backend APIs and signal authority. No dependency or physical output changes.

### Pedestrian presentation

The optional Three.js preview replaces pedestrian box proxies with persistent volumetric figures (head, torso, separate arms, legs, shoes). PedestrianMotion follows canonical observed positions, bounds interpolation to 450 ms, derives gait from observed displacement, stops gait when stationary/paused, and resets on backwards/large jumps, source/density/clock changes or gaps. RoadRenderer retains mesh groups by existing pedestrian slot ID and color; removes absent groups and disposes owned materials. Shared geometry, mirrored heading, curb elevation and existing animation scheduling are retained. No extrapolation, new crossing authorization, simulator speed or controller change. Legacy CSS remains default and retains the source-coordinate editor and overlays. No API, dependency or physical-output changes.


### 0_6_5 optional tracking / experiment evidence

Camera AI Preview optionally presents observed trails, distinctly dashed expiring predictions and ID/class/speed/waiting visibility controls. Traffic Analytics adds a read-only Experimental tracking tab using existing serial polling; no tracking settings/history page or signal authority. Explicit valid calibration is required for physical measurements; default-off and unknown values remain visible as unavailable. Network comparisons under Simulation Experiments reuses stored seven-policy experiment results, table/charts/provenance, CSV/ZIP and combined metadata-only evidence export. Combined endurance supplied by a caller remains unverified. Stable release acceptance is recorded in VERSION; representative tracking accuracy, resource/endurance, migration, manual UI/hardware qualification and physical authorization remain separate open gates.
