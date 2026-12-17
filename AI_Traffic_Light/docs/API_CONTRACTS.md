## V0558 synthetic speaker internal contract

No HTTP/API changes. `FakeSpeakerDemo.play(prompt_id, volume_percent, duration_ms)` accepts only the two demo notice IDs, integer normalized volume 1–100 and the existing integer lease 1–2000 ms, delegating the request to the fake controller. Local status adds `capability: synthetic_speaker`, `speaker_state` (off or simulated_active), `prompt_id`, `prompt_text`, `volume_percent` (all null when off), maximum synthetic bounds, simulation-only `device_capability` (available means enabled and connected, not armed), `audio_playback: false`, and `physical_speaker_available: false`. Existing physical capability advertisement remains unavailable. Physical speaker integration is BLOCKED: hardware model, amplifier/driver, electrical specifications, acoustic limits, independent hardware fail-safe and controlled-bench authorization remain unconfirmed or unavailable. No acoustic or physical safety validation was performed. Physical lighting also remains blocked.

## V0557 synthetic lighting internal contract

No HTTP/API changes. `FakeLightingDemo.pulse(duration_ms)` delegates to the existing fake demo indicator. Local status adds synthetic `capability: synthetic_lighting`, binary `lighting_state`, `max_duration_ms`, a simulation-only `device_capability` descriptor (available means enabled and connected, not armed) and `physical_lighting_available: false`. Existing `physical_output_allowed: false`, synthetic provenance and physical camera capability projection remain unchanged. No physical lighting advertisement or command. Physical integration is BLOCKED: lighting model, voltage/current requirements, driver/electrical interface and controlled-bench authorization remain unconfirmed; an independent hardware fail-safe is not implemented. No physical testing or electrical safety validation was performed.

## V0556 fake bench output internal contract

No HTTP/API change. The isolated Python `BenchOutputController` defaults to disabled and accepts only `FakeBenchAdapter`. Explicitly connected/armed test harness may request only `demo_indicator` with integer duration 1–2000 ms; acknowledgment must match command ID, be accepted, and fall within 100 ms and lease deadline. Invalid, overlapping or failed commands disarm and clear the fake output. A connection-generation change invalidates prior arming. Status carries `physical_output_allowed: false` and `provenance: illustrative/synthetic`. The local authorization boolean is not physical-device authorization. No physical capability advertisement, service instance, network transport, endpoint, or automatic output. Monotonic watchdog checks are evaluated on operations/tick, not a physical watchdog guarantee.

## V0555 camera setup status consistency

No endpoint or response-schema change. `GET /api/camera/remote/status` performs its existing optional selected ESP status probe outside the manager lock, then takes a coherent local selection/profile/session/cache snapshot. If the active camera changes during the probe, returned active identity, selected session fields and selected contract all describe the newly selected profile; no stale cross-source metadata is mixed. An unsuccessful initial Connect preserves its per-session error while leaving `configured: false`; a saved profile's `device_contract.health.state` is `error` when an attempted connection failed, rather than `not_connected` without any diagnostic. Explicit retry uses existing Connect route and a successful verified connection clears the error. No output or automatic image transfer occurs on Connect. Runtime error is not persisted. Existing selected-source mutation APIs retain their prior semantics; no multi-client command lease is introduced.

## V0554 device capability/health projection (additive)

The existing `GET /api/camera/remote/status` envelope remains unchanged and retains all previous fields. Each saved camera in `data.cameras[]` adds a read-only `device_contract`. The top-level `data.device_contract` represents the selected camera using that camera's source-qualified summary and is `null` without a saved selection; it does **not** imply the other legacy top-level selected-status fields are guaranteed atomic under concurrent selection changes.

```json
{
  "schema_version": 1,
  "source_id": "esp32_cam_01",
  "device_type": "esp32_camera",
  "control_owner": "pc_studio",
  "capabilities": {
    "camera_input": {"direction": "input", "support": "implemented", "available": false},
    "lighting_output": {"direction": "output", "support": "unavailable", "available": false},
    "speaker_output": {"direction": "output", "support": "unavailable", "available": false}
  },
  "health": {
    "state": "not_connected",
    "control_connected": false,
    "reachable": false,
    "streaming": false,
    "transport_connected": false,
    "frame_fresh": false,
    "frame_age_ms": null,
    "last_error": null
  },
  "physical_output_allowed": false
}
```

The above is an **illustrative response for a saved, disconnected ESP**, not measured device evidence. For simulated sources, `device_type` is `simulation_camera`, camera support is `simulation-only`, and `control_connected`/`reachable` are null. The ESP input is reported available only when streaming and connected with a non-stale original cached frame; `support: implemented` describes the PC software input adapter, not a verified attached device. Health `state` is one of `not_connected`, `unreachable`, `connected`, `reconnecting`, `waiting_for_frame`, `streaming`, `stale`, `paused`, `error`, `simulated`, or `idle`. No physical output capability can be inferred or commanded, and profile persistence remains V1. Existing consumers may ignore the new fields.

## V0552 camera transport diagnostics (additive)

`GET /api/camera/remote/status` preserves existing fields and adds `frame_age_ms` (nonnegative milliseconds since the original cached PC receive timestamp, null when no frame), `frame_stale` (disconnected or over 5000 ms while streaming), `repeated_source_frames` and `source_sequence_resets` counters on the selected ESP status. Each saved physical `cameras[]` entry also exposes these fields, `last_frame_interval_ms`, `source_sequence_gaps`, `stream_reconnects` and `session_recoveries`. The one-camera session status may derive its age from the latest transport completion when queried directly; manager status uses the original immutable cached-frame timestamp. `measured_fps` is a smoothed receive-rate indicator, shown as zero while stale/disconnected, not ESP acquisition speed or network latency. Sequence gaps are inferred within an open TCP stream; missing frames between reconnects cannot be measured. Duplicate source sequence plus uptime packets are not republished. No response envelope change, extra JPEG decode or physical signal output.

## V0542 HTTP/ESP camera-frame validation separation

`POST /api/camera/frame` invokes strict decodability and maximum 16,777,216-pixel validation before storing an uploaded image. Other callers of the shared `CameraFrameService.store_upload` retain the previous lightweight type/header check, including the high-frequency physical ESP TCP JPEG receiver. This avoids decoding each ESP stream frame twice or breaking TCP transport fixtures. The HTTP endpoint preserves stable 422 `CAMERA_FRAME_INVALID`, 413 `CAMERA_FRAME_TOO_LARGE`, 8 MiB body cap, request IDs and existing success/error envelopes.

## V0541 Camera frame upload decoding integrity

`POST /api/camera/frame` retains the existing PNG/JPEG content types, 8 MiB body limit, standard request-ID envelopes and existing error codes. A frame must now decode successfully and match its declared PNG/JPEG type and header dimensions; truncated or mislabeled payloads return 422 `CAMERA_FRAME_INVALID` without replacing the prior valid frame. Before decoding, images declaring more than 16,777,216 pixels also return 422 `CAMERA_FRAME_INVALID`. The existing 413 `CAMERA_FRAME_TOO_LARGE` byte-limit behavior remains unchanged. This affects only raw legacy frame uploads, not ESP TCP transport, simulation agents or physical signals.

## V0525 Per-camera AI diagnostics (additive)

`GET /api/inference/cameras/{source_id}` preserves its `{source_id,frame,error}` payload and standard request-ID envelope and adds `diagnostics: {inference_latency_ms?,source_timestamp_ms?,source_frame_number?,source_origin?,frame_age_ms,fresh}`. Latency is measured during the processing attempt; age is computed from the stored source-frame timestamp. `fresh=false` when no usable result, when the model changes, when the source or simulation mode retires, or when the frame exceeds the existing 5-second freshness bound. Unavailable measurements remain absent/null; synthetic values are not represented as camera performance measurements. Camera AI Preview displays source-specific age, latency and freshness.

# API Contracts — current camera and junction-network highlights

## V0515 simulated-camera 3D preview (read-only)

`GET /api/camera/simulation/scene?source_id=simulation_camera` supports only the four saved simulation IDs: `simulation_camera`, `simulation_camera_b`, `simulation_camera_c`, `simulation_camera_d`. It returns the existing `{ok:true,data,meta:{request_id}}` envelope. Data includes `source_id`, `frame_number`, `received_at_ms`, `width`, `height`, `simulation_time_seconds`, `paused`, `density`, `signal:{phase,vehicle_go,pedestrian_walk,seconds_remaining}`, `vehicles:[{id,x,y,width,direction,vehicle_type,color}]` and `pedestrians:[{id,x,y,direction,color}]`. Positions are original 1280×720 camera-simulation coordinates; they are never converted to calibrated real-world 3D or physical camera viewpoints. Each A/B/C/D UI view uses a different orbit preset of the one shared scene. Invalid source IDs return 422 `CAMERA_SOURCE_INVALID`; simulation stopped returns 409 `CAMERA_STREAM_NOT_STARTED`. Reads refresh existing simulation state but do not configure/change signal policies. The legacy 2D frame/MJPEG APIs and AI, capture, region and ESP contracts remain unchanged.


## V0514 Network movement conflicts (simulation-only)

Crosswalk `network.links[]` accepts optional `movement_conflicts`: a unique array of `vehicle_vehicle`, `vehicle_pedestrian`, `pedestrian_vehicle`, `pedestrian_pedestrian` (ordered source/destination link endpoints). Invalid, repeated or unsupported values cause the existing 422 validation error. An omitted/empty array is backward-compatible and means no interlock for that link.

`GET /api/traffic/crosswalk-signals` now returns independent virtual signals projected through the Network interlock when conflicts are configured. Top level `coordination_enabled` and `movement_conflicts_configured` identify active virtual interlocking. Each node reports `coordination_status` (held/permitted/independent/unavailable), `coordination_reason` and optional `coordination_wait_seconds`. During hold, `signal.phase_key="coordination_hold"`, `phase="all_red"`, `vehicle_go=false`, `pedestrian_walk=false`, `seconds_remaining=0`, plus original requested phase and blocking crosswalk. A held node's local virtual clock does not progress until granted. No hardware command or new API route is added.

## V0512 emergency corridor follow-up

Saved Network links optionally accept `emergency_route` as `source_to_destination` or `destination_to_source`, with omission meaning Off. Multiple conflicting configured priority paths return 422. `GET /api/traffic/crosswalk-signals` may include the source/reason/expiry of a one-shot virtual emergency priority and now reports `coordination_enabled` when explicitly configured. No physical actuation endpoint is added.

## V0512 Automatic per-crosswalk camera observation bridge

No new endpoint. `GET /api/traffic/crosswalk-signals` retains the existing envelope and adds/updates each crosswalk's `observation_provenance: camera_ai|unavailable`, `camera_sources`, `camera_coverage: complete|partial|unavailable`, `region_class_counts`, and `source_timestamp_ms` when available. The response also includes `virtual_preview_enabled`; each source status may be `virtual` when real ESP camera AI drives software-only preview signals. No real hardware output occurs.

The running inference service maps each valid camera detection frame to saved Side A/B polygons and the corresponding independent **simulation** controller. It publishes per-class physical-region counts under both `region_id` and qualified `crosswalk_id:region_id` keys for existing scenario zone-class conditions. Counts for two recent synchronized views are averaged. Frames older than 5 seconds, models replaced/unloaded, unregistered/missing sources, and detection errors do not refresh observations. Valid frames with no objects produce zero counts.

`available_metrics` in controller observations explicitly declares calibrated metrics. Camera region-only observations set it empty, so pedestrian waiting, crossing and vehicle queue metrics cannot be inferred from generic polygons. Existing global traffic observation callers without this field retain previous behavior. No change to real traffic actuation or Network conflict coordination.


## V0511 Crosswalk signal controllers

`GET /api/traffic/crosswalk-signals` returns the standard request-ID envelope with `simulation_only`, `simulation_enabled`, `simulation_paused`, `coordination_enabled:false`, `movement_conflicts_configured:false`, `hardware_actuation_enabled:false`, and `crosswalks` keyed by existing saved Crosswalk ID. Each entry includes isolated `signal` (or null when simulation off), `controller_id`, `status`, `neighbors`, `observation_provenance` and `coordination_reason`. Each runtime uses the existing signal phase machinery. Legacy `/api/traffic/signal-status` is unaffected. Separate observation and test-input internal hooks are reserved for later camera mapping and coordination; not exposed as physical controls.


## V0510 timing and live adjustments

No new signal REST endpoints: `GET/PUT /api/traffic/signal-rules` persists both default timing and the new UI's ranked scenario templates. The backend `ALLOWED_METRICS` now accepts `phase_remaining_seconds` as an evaluated read-only metric, derived from the protected current phase. A rule can combine `pedestrians_crossing >= 1` and `phase_remaining_seconds <= 3` to request bounded clearance hold.

`GET /api/traffic/signal-status` remains a shared single simulation/prototype state; it is not a per-crosswalk controller. Network shows lamps only for the crosswalk assigned the current simulation source and marks other crosswalks unverified. Adjacent links provide advisory notices only; they do not change traffic signals or imply conflicts. Emergency class rules request protected phases through existing simulation rules; they do not flash vehicle green or command physical roads.


## V059 global camera inference (preview-only)

- `POST /api/models/upload?model_id=<safe-id>` accepts raw application/octet-stream .pt weights (limit 200 MiB), stores them as a new `outputs/training/<safe-id>/weights/best.pt` without overwrite and returns the standard model registry envelope. Reject invalid model IDs, duplicate IDs, empty or oversized uploads. Uploaded weights must still be explicitly loaded; unsupported model files can fail during activation.
- `DELETE /api/models/{model_id}` rejects deletion of the active model with 409; activation remains `POST /api/inference/load`.
- `PUT /api/settings/runtime` adds optional `inference_interval_ms` (100–2000; default 500) to existing persistent settings. `default_confidence` is the global inference threshold. `live_poll_interval_ms` continues to control camera status polling, not inference.
- `GET /api/inference/cameras/{source_id}` returns `{"source_id": "...", "frame": <detection-frame-or-null>, "error": <null-or-message>}` inside the normal API envelope. These observations originate in one background worker using the same active model across saved live ESP streams, saved simulated cameras and recent legacy frame receiver uploads. The worker processes newest available frames on a best-effort interval without queued backlogs and prevents stale results from appearing current.
- `GET /api/camera/preview/{source_id}` returns a current JPEG/PNG from a registered camera without changing active selection. Image responses retain X-Request-ID. The frontend counts classes only within the selected camera's configured Side A/B region polygons; cross-camera counts are *not* deduplicated or summed.
- The existing selected-source `GET /api/inference/detections`, `GET /api/traffic/state`, tracking, capture, signal rules and Network overview keep their previous single-current-source semantics; do not misrepresent global preview detections as traffic-controller observations.



## V057 Crossing Network graph (additive to Crosswalk schema 1)

`GET /api/crosswalks` and `PUT /api/crosswalks` continue using `schema_version: 1`. An **optional** `network` object contains `positions` (a map of saved crosswalk IDs to finite numeric x/y percentages 0–100) and `links` (at most 64 named crossing-to-crossing connections, with distinct existing source/destination crossing IDs and `source_edge`/`destination_edge` values 1–4). At most 32 saved crossing positions are permitted; duplicate or reverse-equivalent endpoint/edge connections are rejected with the existing CROSSWALK_INVALID (422) error, preserving the previously saved JSON. Older records without `network` round-trip unchanged.

A Network box is derived automatically from each saved `crosswalks[]` entry, whether or not its ID has an explicit position; the default visual layout is computed in the frontend. When a crosswalk is removed through Crosswalks, its visual links and position are removed in the same atomic save. Crossing names/camera assignments remain defined only in Crosswalks; Network does not introduce a second registry.

`GET /api/traffic/network/overview` adds `crosswalk_region_counts` from its existing selected-source traffic-state computation, without triggering a second detection pass. Network boxes display assigned camera connectivity; region counts are available only for a currently inferred source. Unobserved cameras have no fabricated occupancy. Connections represent configuration metadata only, not observed traffic transfers or live signal control. V059 background detection is separate from Network overview.

## V056 One physical region with two camera polygons

Each newly created crosswalk region is **one logical region** with a stable internal `id` and an editable shared `label`. It retains `vertices` for older clients and may contain `vertices_by_side: {"a": [[x,y], ...], "b": [[x,y], ...]}` (one or both keys; each polygon is a validated convex quadrilateral in the existing 1280 × 720 reference frame). Region Editor does not expose backend IDs. Side A and B coordinates are edited separately and saved atomically through the existing crosswalk PUT endpoint, without changing schema version 1. Missing `vertices_by_side` falls back to the legacy `vertices` polygon. Earlier side-scoped `camera_side: "a" | "b"` records remain side-scoped; their associations are not guessed or silently rewritten.

`GET /api/traffic/state` provides `crosswalk_region_counts` only for a camera source with a current inferred frame. Its keys `crosswalk_id:side:region_id` and `camera_region_id` distinguish the two camera views, while `physical_region_id` (`crosswalk_id:region_id`) links them to the **same physical area**. `class_counts` and `total` represent per-frame observations from one active camera; do **not** add A/B counts to infer unique pedestrians or vehicles without multi-camera identity matching. V059 runs independent background detection for multiple saved camera feeds, but does not perform inter-camera deduplication or physical signal control. This older traffic-state route remains selected-source-only.

## V054 Camera-specific regions and live counts

`camera_side` is optional on schema-1 crosswalk regions (`a` or `b`); missing values preserve legacy shared geometry. Per-frame active-source detections are counted by region under `crosswalk_region_counts` in `GET /api/traffic/state`, keyed `crosswalk:side:region`. Each result contains camera source, region ID, display label, per-class counts and total. The legacy traffic-state observation remains selected-source-only; V059 adds independent per-camera preview inference without signal policy changes.

## V0323 Crosswalk shared quadrilateral regions

Crosswalk schema version **remains 1**. Each crosswalk has an optional `regions` list (missing in older records means `[]`), up to 24 regions per crosswalk, with unique `id`, `label` (1–120 characters), and `vertices` holding exactly four integer `[x, y]` points. Coordinates use the editor's 1280 × 720 reference view (inclusive bounds) in clockwise or counterclockwise order; the outline must be a non-degenerate convex quadrilateral. Invalid data uses the existing `ATL-CROSSWALK-001` (422), and the prior data remains intact. Regions are shared crosswalk metadata, **not independently calibrated** for two physical camera perspectives and do not activate AI counting, inference or signal logic. No new endpoints.

Junction Network, Camera Sources and Crosswalks use the existing global camera simulation endpoints (`POST /api/camera/simulation/start` and `/stop`) and one shared simulated camera. A simulated junction does not create a simulated camera per crosswalk or per intersection. Physical ESP stream workers are paused by the existing camera service while simulation runs.

## V0320 Crosswalk configuration

`GET /api/crosswalks` returns `{"schema_version":1,"crosswalks":[]}` when empty. Crosswalk entries contain `id` (unique letter-first token, up to 64 chars), `label` (1–120 chars), `location` (0–160 chars), and nullable `camera_side_a_id` and `camera_side_b_id` source IDs.

`PUT /api/crosswalks` accepts `{"config":{"schema_version":1,"crosswalks":[...]}}` to atomically save the whole set (up to 32). Assigned camera IDs must have valid existing camera-source syntax and differ within a crosswalk; references to deleted saved cameras remain visible until deliberately reassigned. Crosswalk source IDs refer to the existing remote-camera registry and do not initiate streams.

Both routes use the standard request-ID success/error envelope. Invalid records return `ATL-CROSSWALK-001` (422); persisted read/write failures return `ATL-CROSSWALK-002/003` (500). This is configuration metadata only, not simultaneous multi-camera inference or traffic-signal control.


Existing non-described contracts remain unchanged. All JSON success/error responses retain the standard envelope and request ID conventions.

## V0324 Cardinal-edge crosswalk assignments

The existing schema-1 `intersections[]` record optionally includes:

```json
"crosswalk_edges": {
  "north": "crosswalk_1",
  "east": null,
  "south": "crosswalk_2",
  "west": null
}
```

Each of the four cardinal edge keys is optional on input; omitted keys and older records without `crosswalk_edges` normalize to `null`. Values are either `null` or a crosswalk ID matching the existing letter-first ID token syntax (1–64 chars). One crosswalk ID can belong to only one edge across the entire network. Unknown directions, invalid IDs and duplicates return `ATL-TRAFFIC-013` (422) without overwriting the previous JSON. Mappings are stored in the existing `config/intersections.json` file and returned by `GET /api/traffic/network` and the network overview; no new endpoint is introduced.

Crosswalk definitions continue to live in `config/crosswalks.json`. The backend deliberately retains a mapping to a deleted crosswalk for operator review, and the inspector marks it missing. Junction-edge mapping is configuration metadata only and does not modify real or simulated signal decisions.

## V0311 Junction Network configuration

`GET /api/traffic/network`

Returns the persisted logical intersection network plus `config_path`, `cooperative_control_active: false`, and `prototype_only: true`.

The existing schema remains `schema_version: 1`. V0311 extends each `intersections[]` object with:

```json
{
  "id": "junction_a",
  "label": "Junction A",
  "enabled": true,
  "source_ids": ["esp32_cam_01", "esp32_cam_02"],
  "primary_source_id": "esp32_cam_01",
  "zone_ids": [],
  "signal_profile": "Normal",
  "position": {"x": 28.0, "y": 42.0}
}
```

Rules:

- one junction may contain zero or more `source_ids` up to the existing configured maximum;
- one source id may appear in only one junction;
- `primary_source_id` is nullable and, when present, must be one of that junction's `source_ids`;
- `position.x` and `position.y` are finite logical canvas percentages from 0 through 100;
- older schema-1 records without `primary_source_id` or `position` remain accepted and receive deterministic defaults when normalized/saved;
- `links[]` retain the existing directed source/destination/approach/travel-time contract.

`PUT /api/traffic/network`

Body remains:

```json
{"config": {"schema_version": 1, "active_intersection_id": "...", "intersections": [], "links": []}}
```

Validation failures continue to use the existing traffic-network error contract. V0311 introduces no new stable error code.

`POST /api/traffic/network/reset`

Resets to the single default prototype junction using the same schema, including its default logical position and primary simulation source.

`GET /api/traffic/network/context?intersection_id=<id>`

Retains the existing per-junction topology context behavior. Configured neighbours remain metadata and do not activate live cooperative control.

## V0311 Junction Network overview

`GET /api/traffic/network/overview`

Returns one observational projection for the Junction Network page. The route is read-only; it does not start/stop cameras, mutate network configuration, run signal arbitration, or create additional inference pipelines.

Top-level data includes:

```json
{
  "schema_version": 1,
  "generated_at_ms": 0,
  "network": {},
  "available_cameras": [],
  "active_source_id": "esp32_cam_01",
  "current_frame_source_id": "esp32_cam_01",
  "observation_intersection_id": "junction_a",
  "observation_provenance": "ai_detection",
  "source_mapping_matched": true,
  "simulation_enabled": false,
  "junctions": [],
  "links": [],
  "warnings": [],
  "summary": {},
  "multi_camera_assignment": true,
  "simultaneous_multi_junction_inference": false,
  "prototype_only": true,
  "scope_note": "..."
}
```

`available_cameras[]` projects saved ESP camera status including source id, host, selected/connected/reachable/streaming state, measured FPS, last success/error and a compact state label.

Each `junctions[]` entry includes persisted identity/layout/source metadata plus:

- assigned camera summaries;
- `camera_count`, `reachable_camera_count`, and `streaming_camera_count`;
- `live.vehicle` total/waiting/load;
- `live.pedestrian` total/waiting/crossing/load;
- current phase/decision/decision reason where available;
- structured event records for current ranked scenario, protected service request, manual/test input or observed crossing activity where supported by the existing live decision context;
- warnings for missing/unassigned source profiles, unavailable assigned ESPs, camera errors, offline primary camera, unmapped current source, or unavailable live traffic observation.

The live-data rule is strict: PC Studio still has one shared selected camera/simulation inference pipeline. Only the junction resolved from the current frame/source receives current live traffic metrics and decision context. Other configured junctions return `observation_provenance: "unavailable"` and unavailable load instead of copying the selected junction's occupancy. Camera assignment does not imply multi-camera fusion, cross-camera identity matching, observed network transfer, emergency recognition, or active cooperative signal control; V059 independently infers camera preview frames without changing this overview.

## Connect

`POST /api/camera/remote/connect`

Connect probes ESP `/status` only and transfers zero image bytes.

The ESP must report:

```json
{
  "protocol": "aitl-camera-v037",
  "stream_protocol": "aitl-tcp-jpeg-v1",
  "camera_ready": true
}
```

V037 PC Studio also accepts `aitl-camera-v036` because V036 uses the same `aitl-tcp-jpeg-v1` wire format. A mismatched older firmware such as V035 returns the existing camera-not-connected error envelope with HTTP 409 and compatibility details. No new stable error code is introduced.

## Start

`POST /api/camera/remote/start`

Body contains:
- `target_fps` 1–30;
- the complete OV2640 settings object;
- legacy `fetch_interval_ms` remains accepted as a compatibility alias.

Ordering:

```text
/stop best effort
/config?<settings + stream_fps>
/start
persistent TCP connect to ESP :81
```

## Persistent image transport

ESP port 81 is not HTTP in V037/V036. It is one private-LAN TCP stream with repeated frames:

```text
ATL1 | uint32 JPEG length | uint32 sequence | uint32 ESP uptime_ms | JPEG bytes
```

All integer fields are unsigned network byte order. Payload length must be 1..`MAX_FRAME_BYTES`. JPEG SOI/EOI markers are validated before storage.

The backend uses exact header/payload reads. On transport failure it probes `/status`; if `session_active=false`, it reapplies retained configuration and `/start` before reconnecting.

V0310 keeps this wire format but tunes the production ESP capture/send implementation; V0311 does not change that transport.

## Browser preview

`GET /api/camera/live.mjpeg`

This HTTP endpoint remains multipart MJPEG. It relays the latest PC-side frame; the browser does not connect to the ESP binary stream directly. Physical frame delivery remains event-driven.

Response disables caching/transformation/buffering where supported.

## Remote status

`GET /api/camera/remote/status`

Existing fields remain, with these V037 semantics/additions:

- `transport`: `idle` or `tcp_jpeg`;
- `stream_protocol`: `null` or `aitl-tcp-jpeg-v1`;
- `stream_url`: `tcp://<private-ip>:81` when configured;
- `source_sequence_gaps`: inferred missing ESP source sequence values;
- `last_remote_sequence`;
- `last_source_uptime_ms`;
- existing connection/recovery/FPS/byte fields remain.

Private RFC1918 IPv4 restriction remains. No redirects or public-road signal-control API are introduced.

## Saved multi-camera registry

The saved multi-camera registry retained from V036 provides:

- `POST /api/camera/remote/cameras` — save/update one ESP profile (`host`, `source_id`, `target_fps`, complete settings) and select it;
- `POST /api/camera/remote/select` — select an existing saved ESP without stopping other ESP streams;
- `DELETE /api/camera/remote/cameras/{source_id}` — stop/disconnect that ESP if needed and remove its saved profile.

`GET /api/camera/remote/status` remains backward compatible for the selected camera and additionally returns `active_source_id`, `camera_count`, `cameras`, `multi_camera`, and `max_saved_cameras`. Each `cameras[]` item reports its saved IP/settings plus connected/streaming/reachability state.

Profiles are stored locally in `config/remote_cameras.json` using the existing atomic JSON-store helper. Socket state is never persisted: after PC Studio restarts, the list/settings are restored but devices must be connected again.

Several ESP streams may be active simultaneously. Each has its own TCP worker and newest-frame cache. Only the selected ESP publishes into the existing global `CameraFrameService`; Dataset Capture, zones, legacy inference/tracking and analytics continue to consume one unambiguous active source. V059 Camera AI Preview separately reads the per-camera background inference worker. Selecting another already-running ESP promotes its cached newest frame only when it was received recently; otherwise the previous physical frame is cleared and the shared pipeline waits for the next fresh frame from the selected ESP. The selected and background inference views use the same process-local observation frame number and original PC receive timestamp. Frame numbers identify accepted observations, not selection events, and may decrease when switching sources. The ESP wire sequence remains available through the existing remote-sequence diagnostics.

## V037 R6 quality-preserving transport telemetry

A V037 R6 device `/status` additionally reports:

- `quality_preserving_transport: true`;
- `adaptive_quality_enabled: false`;
- `configured_jpeg_quality` and `effective_jpeg_quality` (R6 keeps them equal);
- `configured_frame_size` and `effective_frame_size` (R6 keeps them equal);
- `send_ewma_ms`: exponentially weighted send time;
- `transport_slow_frames`: frames whose send time exceeded the requested frame-period budget;
- `wifi_bssid` and `wifi_channel`: current AP identity/channel alongside existing `rssi`;
- `wifi_disconnects` and `wifi_reconnects`: ESP-side connection transition counters;
- existing `last_frame_width` / `last_frame_height`, frame byte count and send diagnostics.

For same-candidate compatibility, the previous `adaptive_quality_adjustments`, `adaptive_payload_target_bytes`, `adaptive_local_frame_drops`, `adaptive_window_learns`, `adaptive_resolution_downshifts`, and `adaptive_resolution_recoveries` keys remain present but stay zero in R6. They must not be interpreted as active adaptation.

These fields are diagnostic device telemetry. They do not change the `ATL1` image packet format or PC-side API envelopes.

## V038 one-click camera diagnostics

`POST /api/camera/diagnostics/run`

No request body is required. The endpoint diagnoses the currently selected saved ESP camera. If no saved camera is selected, it returns the existing camera-not-connected error envelope with HTTP 409; V038 introduces no new stable error code.

The route delegates staged testing and state restoration to the camera diagnostic dispatch/service layer. A successful standard-envelope response contains a report with `run_id`, `source_id`, `host`, `overall`, `diagnosis_code`, `title`, `summary`, `confidence`, `checks`, `metrics`, `likely_causes`, `recommendations`, `state_restored`, `restore_error`, `diagnostic_target_fps`, and `prototype_only`.

The diagnostic stages are: repeated direct ESP `/status` probes; firmware/wire-protocol and camera-readiness checks; RSSI/BSSID/channel inspection; direct `ATL1`/JPEG receiving that bypasses the normal PC Studio stream worker; direct receiving while `/status` polling runs concurrently; the normal `RemoteCameraManager` / `RemoteCameraService` managed stream; and restoration of the prior camera/simulation state.

The measurement stream uses the selected profile's saved image settings at a conservative 5 FPS. The service then restores the original saved FPS/settings and prior connected/streaming/simulation state. Diagnostic evidence does not change the `ATL1` packet format, the R6 quality-preserving ESP behavior, or public-road/signal-control authority.

### V038 R2 detailed camera-diagnostic evidence

`POST /api/camera/diagnostics/run` retains the existing envelope and adds detailed report sections: `functionality`, `stability`, and `bottlenecks`. Metrics include control average/p95/max latency, direct-stream sequence gaps and p95 frame interval, bounded load target/achieved FPS and throughput, reconnect result/timing, managed-worker per-phase FPS/counters, total versus unexpected ESP send failures, and diagnostic transition resets. The diagnostic remains state-restoring and does not persist test FPS/settings.

### V038 integrated benchmark and timing follow-up

When the selected ESP reports the R5 transport-benchmark firmware prefix, the same `POST /api/camera/diagnostics/run` action dispatches to the comprehensive transport benchmark rather than rejecting the firmware as production-incompatible. The response additionally includes `transport_benchmark` with the full snapshot/MJPEG/ATL1/DRAM/synthetic/UDP result matrix and may include `pipeline_timing`.

`pipeline_timing` is diagnostic-only evidence for the recommended passing transport. It reports the target frame period, observed frame interval, ESP-reported camera acquisition and socket-send timing samples, the portion of the interval explained by capture+send, the still-unexplained interval, a short independent `/capture` timing probe, comparison rows for direct plain-send / DRAM-copy / synthetic controls when available, a ranked `dominant_remaining_stage`, confidence, conclusions and the next targeted action. It does not claim firmware-level allocation/copy timing unless those timers are actually present.

The integrated timing follow-up intentionally reuses the already-flashed R5 firmware and does not require an ESP reflash. It adds four independent `/capture` samples after the broad matrix and compares each PC-observed request time with the firmware's existing `last_capture_ms` telemetry. A complete but under-target stream is not treated as fully stable merely because all requested frames arrived; target sustainability requires at least 70% of the requested FPS in the benchmark report mapping.

### V038 R8 payload and receiver alternative isolation

When an R5 transport-benchmark report is available, the same one-click action additionally runs a focused R8 follow-up without changing ESP firmware. It derives a reference payload from the median real streaming JPEG sizes rather than from the first `/capture`, then adds exact synthetic internal-DRAM payload tests at 5/10/15/reference/20/25 KiB-class sizes, four PC `SO_RCVBUF` requests, and a fast-versus-artificially-throttled PC receiver-drain A/B. The appended rows remain diagnostic controls and are not automatically promoted into production transport choices.

The response may include `alternative_analysis` and `transport_benchmark.alternative_analysis`. These report the reference real-JPEG byte size, exact-size synthetic-versus-real FPS, payload-size curve, receive-buffer sensitivity, receiver-drain sensitivity, findings, assessed alternatives and a next action. The analysis uses the already-benchmarked HTTP/MJPEG `WiFiClient.write()` paths, ATL1 plain `send()`, staged DRAM, UDP and assessment-only WebSocket/RTSP evidence where relevant. Runtime `SO_SNDBUF` tuning is not reported as tested because ESP-IDF/lwIP does not support changing that option by default. Lower-level raw lwIP `tcp_write`/`tcp_output` remains a future firmware A/B rather than a current implemented path.

### V038 R9 architecture bottleneck isolation

When the selected ESP reports firmware beginning `aitl-0_3_8-r9-architecture-benchmark`, the same `POST /api/camera/diagnostics/run` action dispatches to the focused R9 architecture benchmark. R9 requires the dedicated diagnostic sketch to be flashed first; it is not part of normal production firmware and it does not change the production camera protocol.

R9 physically compares six paths on the same ESP, camera, access point and PC:

- manual `WiFiServer` / `WiFiClient` multipart MJPEG, representing the current/R5-style Arduino writer;
- `esp_http_server` + `httpd_resp_send_chunk()` direct MJPEG, reproducing the older V035 server architecture;
- a FreeRTOS newest-frame producer/cache feeding `esp_http_server`, modeling the Pi-style decoupled producer/consumer design;
- camera-free `esp_http_server` bulk TCP;
- camera-free raw `WiFiClient` bulk with `TCP_NODELAY` enabled;
- camera-free raw `WiFiClient` bulk with Nagle enabled.

The R9 camera configuration restores the older PSRAM-capable two-framebuffer `CAMERA_GRAB_LATEST` strategy for the HTTPD comparison. `/status` also exposes the effective framebuffer count/location/grab mode, HTTPD readiness, reset reason including software brownout evidence, RSSI/BSSID/channel and memory telemetry. Reset reason is evidence only; R9 does not measure supply voltage and a non-brownout reset does not prove that the power rail never sagged.

A successful R9 response additionally includes `architecture_analysis` and `transport_benchmark.architecture_analysis`. The classifier can report `manual_socket_sender_regression`, `capture_send_coupling`, `camera_or_jpeg_pipeline_specific`, `common_network_or_esp_stack_bottleneck`, `httpd_architecture_healthy`, or `mixed_architecture_bottleneck`. Camera-free bulk below 1 Mbit/s is treated as evidence that the slowdown exists outside OV2640/JPEG work; camera-free bulk at or above 5 Mbit/s is treated as substantial common-path headroom. A 1.5x or greater HTTPD/manual frame-rate advantage is evidence against the manual socket writer, while a 1.5x or greater cached/direct advantage at useful target throughput is evidence for capture/send coupling. These thresholds are diagnostic heuristics, not release criteria.

R9 does not automatically replace ATL1, promote a firmware architecture, modify saved camera profiles permanently, add a stable error code, or grant physical/public-road signal-control authority. Any transport chosen from R9 evidence still requires a normal production-firmware patch and the usual owner acceptance workflow.

`GET /api/camera/diagnostics/progress`

Returns the same standard success envelope with the current diagnostic progress snapshot. Fields include `status`, `engine`, `stage`, `current_test`, `test_index`, `frame_current`, `frame_total`, `detail`, `last_line`, `started_at_ms`, `elapsed_ms`, `error`, and a bounded `log_tail`. `engine` may now be `architecture_benchmark` while R9 is active. Progress polling is observational only and does not start, stop or mutate a diagnostic run.


### 0_5_59 internal observation identity

No public response or request fields change. Internal acquisition generation and provenance are not serialized by `CameraFrame.metadata()`; existing source ID, frame number, original PC receive timestamp, image dimensions and origin retain their meanings. Existing lifetime checks and expiry remain authoritative.


### 0_5_61 tracking scope

Existing tracking/detection response fields remain unchanged. Live tracking annotations are suppressed for stale, mismatched or previously consumed inactive observations, and tracking status returns empty active tracks when no current matching observation scope exists. Cumulative counters are retained; old flow history is not reclassified. No independent multi-junction flow claim.


### Source-qualified traffic observations (0_5_62 candidate)

Selected-source analytics now preserve original source ID, explicit junction mapping, acquisition timestamp/frame and provenance in newly recorded flow events. Flow JSON returns per-source/junction/provenance summaries without cross-camera summation; historical aggregate records remain readable with unknown attribution. The additive traffic_observation projection reports sampled region occupancy, stationary waiting candidates and unavailable state with null metrics. The queue heuristic uses an 8-reference-pixel radius for at least 1000 ms in a configured waiting/queue zone, not calibrated speed or a verified traffic queue. New occupancy history samples retain attribution. Existing aggregate summaries, CSV columns, zones, selected-source architecture and virtual signal authority remain unchanged.

No simultaneous tracking or independent live observations for inactive sources; no unique-object fusion. Stationarity is sampled image-space evidence; unconfirmed objects may still be waiting, and region geometry/calibration are user configured. Lifetime is checked before tracking and before persistence/projection; concurrent source switching and inference remain nontransactional. Existing aggregate history and CSV retain legacy semantics. External uploads are not verified ESP observations. Physical lighting/speaker and actual ESP measurements remain blocked/outstanding.

`GET /api/traffic/state` adds `traffic_observation`: `available`, `source_id`, `intersection_id` (null when unmapped), `provenance`, `source_timestamp_ms`, `source_frame_number`, `occupancy` (per-region counts), `queue` (per configured queue/waiting region: `role`, `sampled_presence`, `stationary_candidates`, `unconfirmed_waiting`, `method`); unavailable occupancy/queue are null. Qualified data include lifetime generations. `GET /api/traffic/network/overview` adds `junctions[].live.traffic_observation`, unavailable unless the fresh selected observation explicitly matches the junction. `GET /api/traffic/flow` adds `by_source` and `summary_scope`; events expose source/junction/provenance (historical null/null/unknown). `GET /api/traffic/history` points expose source/junction/provenance. CSV headers and existing fields remain unchanged. Legacy aggregate names such as `unique_passages` count track-line events, not unique objects across cameras.


### Frontend polling and request cancellation (0_5_63 candidate)

The existing useSerialPolling hook delegates single-flight task ownership to a small tested pollingScope core. Committed scope changes, disabling and unmount retire an AbortController; the current in-flight promise remains owned until settlement. Retired errors are suppressed, and migrated callers use isCurrent before publishing. apiClient propagates cancellation without logging it as a transport failure or substituting fallback data, preserving genuine API error codes/request IDs and legacy fallback behavior for other callers. Analytics reads use strict typed requests, filter-keyed results and explicit unavailable display; camera AI preview scopes by camera and active model; dataset label reads cancel on capture changes. No new dependencies, endpoints, backend, UI redesign or signal changes.

Cancellation is client-side and does not guarantee the server stops work. Existing zero-argument polling callers retain their legacy publication behavior until individually migrated; scope retirement suppresses hook-level errors but cannot prevent an unguarded callback from writing. AI preview context polling guards publication but its three underlying reads are not aborted. Genuine errors in analytics now show unavailable rather than fallback zero (intentional behavior correction). Full browser rapid-navigation, React lifecycle and owner Windows/ESP checks remain outstanding. No physical output authorized.


### Simulation engine evaluation (0_5_64 candidate)

No HTTP or saved schema changes. The optional offline CLI emits evaluation-only JSON, schema_version 1; status pass/fail/blocked and explicit evidence label, fixed seed, step, horizon, platform, runs (empty if blocked), and optional engine version, trace summaries or error. Not a production endpoint, field measurement, or simulation scene replacement. Existing camera/scene and signal contracts are unchanged.


### Fixed-step legacy simulator adapter (0_5_65 candidate)

No HTTP or saved schema change. Scene time advances in completed 50 ms fixed steps, with an internal retained remainder and existing two-second catch-up cap. Optional deterministic seed/clock injection is a Python constructor test seam only, not a new runtime setting or public command. All camera IDs, 1280 × 720 coordinates, frame identity, pause/status keys, protected policy, physical camera and error/envelope contracts are preserved in design; integrated validation pending. No change to public-road actuation prohibition.


### Frontend dependency security remediation (0_5_66 candidate)

No HTTP, error envelope, saved schema, simulator, camera, or signal-control contract changes. Frontend build dependencies and CI audit gate only.

### Optional SUMO shadow diagnostics (0_5_67 candidate)

`GET /api/camera/simulation/shadow` uses the existing success envelope and never advances simulation. Default: `status: disabled`, `provenance: synthetic_sumo_shadow`, `snapshot: null`. When explicitly enabled for controlled local evaluation, `status` is idle/starting/running/unavailable; `reason`, `generation`, `legacy_steps`, `requested_phase`, `applied_permission` and `snapshot` are diagnostic-only. Snapshot contains seed, tick, time_s and agents with kind, engine_id, namespaced id, x_m, y_m, speed_m_s and road_id in synthetic SUMO network coordinates (not camera pixels). Snapshot may lag committed legacy ticks; reset/stop/failure invalidates publication. No POST, new saved config, physical output, detection or signal-control authority. Controlled native validation and dependency metadata checks passed on 22f. Keep disabled by default; opt in only for trusted local synthetic evaluation. Owner acceptance pending.

### V0571 internal lane scenario (0_5_71 candidate)

No HTTP or saved configuration change. `GeneratedSession(seed, lane_scenario=True)` selects a trusted generated isolated lane fixture; default `False` preserves the previous controlled shadow session. `LibsumoSession(..., controlled=True, lane_scenario=True)` selects the private child worker; uncontrolled lane selection is rejected. Diagnostic snapshot fields, ownership and permission provenance are unchanged. No new authority or physical outputs.

### V0572 internal corridor session (0_5_72 candidate)

No HTTP, saved topology or diagnostic schema change. `CorridorSession(seed)` owns a trusted generated temporary fixture and private native worker. `set_junction_phases` accepts exactly A and B with known protected virtual phase strings; invalid inputs are rejected. `last_permission` is a per-junction mapping only for the internal corridor session; existing single-junction session permission string and public diagnostic contracts are preserved. No physical or live control authority.

### Update 28c experimental native projection (not a release)

`GET /api/camera/simulation/native-projection` uses the existing success envelope. Disabled unless both process environment flags `MESH_SUMO_SHADOW=1` and `MESH_SUMO_PROJECTION=1` are set. Status disabled/idle/starting/running/busy/unavailable; provenance `synthetic_sumo_projection`; generation when available; snapshot null unless coherent running observation. Successful bundle contains snapshot metadata/agents (native metres and canonical A pixels), `views_png_base64` keyed by four simulation view IDs, and `agents_csv` from the same snapshot. A read does not advance simulation; tick may lag legacy clock. In-flight old-generation results are discarded. No saved setting, authoritative frame, capture, editor, detection or signal-control change. Restart without projection flag for rollback.

### Update 28d scene-only projection (not a release)

Optional `format=scene` on the existing experimental projection GET returns the same status/provenance/generation and snapshot metadata/agents plus canonical A pixel `lanes` (id, kind, points, width_px). No PNG or CSV encoding in this mode. Default `bundle` response preserved. The frontend uses a separately opted-in diagnostic SVG view; no capture, saved source, editor, detector or signal authority change.

### Update 28g exact native binary frame (not a release)

`GET /api/camera/simulation/native-frame?source_id=simulation_camera&generation=1&tick=0` requires a current opted-in shadow observation. Returns PNG bytes, `X-Camera-Source` (native_eval generation namespace), `X-Frame-Number`, `X-Native-Generation`, `X-Received-At-Ms`, `X-Observation-Origin: synthetic_sumo_projection`, request ID and no-store. Both projection formats add snapshot received_at_ms. Exact snapshot only; disabled/busy/stale/retired 409; invalid view 422. Bundle and binary requests share a single current validated publication; scene-only does not encode. No selected/saved camera, capture, AI or signal authority change.

### Standalone native evaluation (Update 28 milestone, not released)

GET /api/camera/simulation/native-evaluation returns explicit disabled/idle/running/unavailable, epoch, generation, optional native scene, mode, density and physical_output_allowed:false. With startup flag MESH_SUMO_NATIVE_EVALUATION=1, POST /start requires epoch/generation, density, fixed/adaptive mode and optional seed; /step requires epoch/generation/current tick and 1–25 steps, max 2500 per run; /pause requires exact tick and boolean; /stop retires generation. No automatic stepping. GET /frame, /capture, /export require epoch/generation/current tick; frame additionally requires simulation view ID, capture returns exact four PNGs + metadata + scene/CSV ZIP, export returns separate normalized physical-gate schema with provenance and observed routes, not legacy metrics. Stale or disabled commands return 409, invalid bounds 422, native failure 503 and retirement. No saved camera or production capture/control change.

### Native integration and acceptance batch (not released)

Native projection scenes now add coordinate_space=native_projection_v1 and layout_id (SHA-256 of geometry and projection). GET /api/camera/simulation/native-evaluation/view requires epoch, generation, tick and source_id; returns the exact view-specific projected agents and lane points, namespaced source_id, view_id, frame_number, and legacy_editor_compatible=false. Existing canonical scene and PNG/capture contracts retained. POST /api/traffic/native-experiments requires current idle evaluation epoch/generation, density, seed, duration_seconds (30–500) and optional existing profile; runs bounded fixed/adaptive native comparison with one saved-policy copy, returns ZIP with manifest, policy, fixed/adaptive JSON and normalized_gate_comparison.csv. Never imports these metrics into the existing legacy experiment store. Disabled/stale/active session conflict 409, invalid settings 422. Native client playback uses one existing /step command per sample, no autonomous server timer.

### Reconciled native draft and evidence additions

POST /api/camera/simulation/native-evaluation/region accepts epoch, generation, tick, source_id, coordinate_space=native_projection_v1, layout_id and four ordered convex vertices in view pixels. Returns counts, agent_ids, polygon and exact identity, persisted=false; invalid geometry 422, mismatch/stale 409. Capture ZIP adds coordinate_contract.json. Native experiment ZIP retains saved policy and existing files and adds deltas.json, demand_digest in manifest, derived_metrics in arm exports. No legacy experiment schema changes. Snapshot signal includes applied_vehicle_go and applied_pedestrian_walk separately from requested state. Existing endpoint URLs and native coordinate IDs retained.

### S04 native evaluation geometry and waiting episode evidence (unreleased)

The optional native evaluation start and native comparison requests add `geometry` (`standard`, `compact`, `elongated`; default `standard`). These select trusted synthetic four-arm approach lengths (100/100, 60/60, 100/60 m east-west/north-south). They do not read or write saved crosswalk geometry or change the original legacy editor pixel plane. The generated network is checked by the existing protected phase mapping, and the projection layout ID incorporates its actual geometry. Native state, export and comparison manifest identify the geometry. Native export adds `waiting_episodes` keyed by vehicle/pedestrian: completed/censored count, completed seconds, censored observed seconds and total observed agent-seconds; the last equals the normalized queue integral. This is not the production legacy waiting-visit contract. Defaults, legacy API and physical safety boundary are unchanged. CI pending.

### S04 exact isolated observation and demand evidence (unreleased)

Native view scene and region response add an observation descriptor identifying epoch, generation, tick, source/view, original dimensions, received timestamp, coordinate-space and layout. It is synthetic ground truth, not detector output or authoritative camera input; capture ZIP retains all four descriptors. Region results additionally expose world-metre polygon vertices derived only from the exact native layout; no legacy polygon conversion or saved region write. Native export includes the declared demand manifest and explicit offered/active/arrived/not-observed-due/not-yet-due/retired-without-arrival ID sets. Missing observations are not arrivals. Lazy per-view frame encoding is exact, validated and retired on failure; same-tick bytes remain cached. Added queue occupied seconds. Existing legacy and physical contracts unchanged.

### S04 shared production scene identity and comparison lifecycle (unreleased)
Legacy simulation scene snapshots now describe the exact published raster, not a later movement tick. Existing canonical agent arrays remain unchanged in meaning; new view_agents are original-image mirrored centers (off-canvas centers may be outside the image). Add shared synthetic scene observation identity with layout hash, published-frame tick kind and input eligibility; not an AI result or permission. Legacy density resets retire the existing mode generation and late inference tokens. Native view identity uses the same descriptor, distinct layout and tick kind, and is never detector-input eligible. Native comparison returns busy state promptly and rejects concurrent start/stop/compare; shutdown cancels and closes the reserved child. Legacy experiment output unchanged by default; optional internal normalized-gate evidence executes the existing production benchmark with the same common gate definition, separate from native demand/geometry and original metric semantics.

Latest camera binary response adds `X-Received-At-Ms` and `X-Observation-Origin`, without changing the image bytes or existing headers.

### S04 common exact simulation observation reads (unreleased)
GET /api/camera/simulation/observation?engine=legacy|native&source_id=... returns one shared observation descriptor, view-space agent centers, sampled time, pause/signal state and explicit editor compatibility. GET /api/camera/simulation/observation/frame requires engine, view source, epoch, generation, tick and layout_id. Exact current publication only; retired/mismatched inputs return 409, invalid view 422. Legacy exact read never advances clock or changes selected source. Native uses its existing guarded lifecycle; native-only view cannot be passed to production inference. Multi-camera legacy AI acquisition now snapshots all requested views under one lock and clock advance. Original APIs retained, original region geometry untouched; differing physical layout and demand remain gated.

### S04 shared legacy world (unreleased)
Live camera and production benchmark use the same pixel geometry, seed/density initialization helpers, movement and recirculation implementation. Historical benchmark demand and metric output remain default; internal live_slot_demand opt-in uses actual camera vehicle types, sizes and RNG order. Neither slot demand is equivalent to native finite scheduled demand. Scene-only native projection defers allocating the raster until requested. No physical authority or selected-engine change.

POST /api/traffic/experiments accepts optional demand_model=historical (default unchanged) or live_slots (shared production camera initialization and 50 ms movement). Live-slot runs persist explicit demand model, step interval, legacy pixel geometry and native_demand_matched=false. Existing comparison metrics and CSV contract are retained; historical records remain readable. Controller input in isolated benchmarks remains synthetic ground truth, not detector results.

### S04 interchangeable finite evaluation lifecycle (unreleased)
Existing native-evaluation start and native-experiments accept optional engine=native (default) or reference. Both execute the same isolated protected controller, generated geometry and finite trip manifest with 0.2 s ticks, frame publication, draft region, capture, export and generation retirement. Reference is a deterministic constant-speed/gap execution without libsumo; it requires trusted netconvert geometry generation and is not the production legacy simulator. Reference origin synthetic_finite_reference_projection and reference_eval source prefix are distinct from SUMO; both blocked by production inference. Exact shared observation reads accept explicit reference engine and reject engine mismatches. Switch resets from tick zero and retires all prior frames. No implicit failover or selected camera migration; historical legacy remains unchanged.

### S04 protected production pixel engine (unreleased)
POST /api/camera/simulation/settings accepts engine=legacy|protected, optional. Legacy is default on stop/start unless explicitly selected while stopped. Active engine switches require paused state and reset the clock, slots, policy runtime and publication generation. Protected retains the legacy camera plane, source IDs, density slot types and 50 ms movement; initial queues moved upstream, occupancy-conditioned admission and no backwards stop-line motion. Existing simulation origin means actual synthetic camera pixels remain eligible for normal detector inference (never ground-truth detections). Frames/captures carry optional simulation_engine=protected. Exact common scene/frame routes require the currently selected engine and generation. Fault retires publication, pauses and rejects resume until reset/rollback. No physical authority; no native SUMO production compatibility claim.

### S04 protected-slot Simulation Lab (unreleased)
Existing POST /api/traffic/experiments accepts demand_model=protected_slots, with actual ProtectedCrosswalk movement/admission at 50 ms, same pixel geometry and seed/density slots as the production camera owner. Fixed/adaptive arms must have equal protected_demand.digest. Slot-specific seeded RNG streams make the nth reentry random draws independent of the order of other slot reentries; actual arrival/reentry positions and counts still depend on traffic policy and following constraints. Requested phase metrics retain existing semantics; applied_phase_time_seconds, admission_hold_seconds, per-sample applied_phase and exact 50 ms admission_trace spans describe actual admission. Applied green duration is used for protected throughput efficiency. Protected CSV appends two applied-phase columns; old historical/live-slot CSV headers unchanged. Normalized gate metrics and reentry counts are saved with protected runs. Controller inputs in benchmark are synthetic ground truth, not measured detector outputs. No native metre calibration, physical output, or production SUMO equivalence.

### S04 native midblock cyclic slots (unreleased)
Native evaluation start/comparison additionally accepts geometry=midblock with engine=native only. It selects a generated horizontal two-direction road with pedestrian-only north/south approaches, one explicitly declared transverse crossing, validated lane permissions/foe matrix/route graph and arrival-driven cyclic slot scheduling. Legacy and existing finite native/reference geometries remain unchanged. Slot manifest is fixed per seed/density and shared between policy arms; journey_manifest, slot_visits, current_visits and trip_accounting describe policy-dependent offered visits. Each active journey has distinct id and scene slot_id/visit; capture agents.csv appends slot_id/visit for this geometry only. Reentry occurs only after observed arrival through validated gate, with deterministic per-slot delay and safe native insertion. Same synthetic native origin, exact layout/epoch/generation/tick guards, no production detector eligibility or saved-zone reuse. No metric or physical pixel calibration equivalence is asserted.

### S04 midblock route and footprint correction (unreleased)
The actual generated network connects NC to CS through :C_w0, :C_c0, :C_w3. Both pedestrian directions now use this same path (NC CS and CS NC) with explicit endpoints and reversed route geometry. Disconnected SC CN is rejected. Cyclic native entries must agree with the parent and child applied permission; arrival requires observed gate entry and exit; collisions/teleports fail closed. Midblock layout identity additionally qualifies the front-centre footprint contract. Scene and capture agent rows carry optional slot_id, visit and vehicle_type, length_m, width_m, eastbound (canonical world orientation; x/y are still mirrored per view). Actual vType dimensions match footprint metadata and 3D mesh. Region point tests still use observed front centre, not body intersection. No automatic saved region translation or detector authority.

### S04 exact native camera workspace and multiview drafts (unreleased)
Camera input workspace optionally opens independent native evaluation (midblock default within that workspace), without starting/stopping or selecting the production camera. Exact PNG reads use the existing /api/camera/simulation/observation/frame with native epoch/generation/tick/layout/source and verify returned camera source, frame number, received time, origin, engine and coordinate headers before display. CORS exposes those existing identity headers for browser verification. Cyclic frames and captures add simulation_engine=native and simulation_demand_digest while retaining synthetic_sumo_projection origin and detector ineligibility. POST /api/camera/simulation/native-evaluation/region/views accepts the same NativeEvaluationRegion request as /region, with mirrorable vertex centres 0..1279/0..719; under one lock returns canonical_polygon, four same-tick qualified polygons/counts/IDs/observations and count_basis=observed_agent_anchor. Reject wrong layout/epoch/generation/tick/coordinate plane; persisted=false and legacy_editor_compatible=false. No automatic translation or saved-zone mutation. Midblock lane scene rows optionally mark surface=polygon for actual netconvert walking areas, not thick centre-lines; projection layout hash explicitly distinguishes this rendering contract, scale and finite geometry contracts unchanged.

### S04 native camera ownership and lossless publication (unreleased)
Start/step/pause/stop accept an optional 32-lowercase-hex camera_owner coordination token. Only an idle service may acquire a new camera workspace lease; a camera-owned generation can be reset/stepped/paused/stopped only by its matching token. Standalone callers cannot take over a leased session, and camera callers cannot take over an existing standalone session. Public scene exposes only camera_owned boolean, never token. POST /api/camera/simulation/native-evaluation/camera-heartbeat accepts epoch/generation/camera_owner and renews the 30 s monotonic lease; camera-release accepts epoch/camera_owner and retires the matching workspace including its child and cached frames. Release is idempotent when no matching epoch/session remains; different active owner rejected. Expiry retires even without another request. Browser requests best-effort release on exit; a lost or aborted start is bounded by the lease. This is local ownership coordination, not user authentication. Native exact frame responses additionally declare X-Detector-Input-Eligible=false, X-Observation-Kind=synthetic_ground_truth and X-Coordinate-Space=native_projection_v1; browser verifies these headers. Capture ZIP adds detector_contract.json with exact observation identities, explicit detector/authority exclusions and no inference claim. Midblock PNGs use fixed seven-colour lossless indexed encoding, same decoded BGR pixels, dimensions, mirroring, coordinate/layout identity and provenance; binary PNG representation may differ. Existing finite fixture, physical and legacy frames unchanged. No region translation, production detector admission or physical control.

### S04 native portable region qualification and worker transport (unreleased)
The four-view region response includes region_profile (schema_version=1, coordinate_space=native_projection_v1, layout_id, canonical_polygon, count_basis=observed_agent_anchor, detector_input_eligible=false). POST /api/camera/simulation/native-evaluation/region/profile accepts current epoch/generation/tick/source_id and a profile; validates same layout, four ordered convex vertices within mirrorable pixel centres, explicit anchor contract and detector exclusion, returns four-view evaluation and requalified profile. Profiles may be exported/imported explicitly as local JSON from native draft editor and reused across generations only on equivalent layout. Not a legacy-zone migration, saved production registry update or detector calibration. Native midblock now uses a dedicated private child interpreter; commands and replies are bounded JSON over local stdin/stdout, no listener or external executable selection. Existing finite/corridor spawn path unchanged; spawn midblock control is internal-only. No API or image-coordinate change from transport.

### S04 native profile roundtrip, frame identity and braking diagnostics (unreleased)
Native canonical region profile vertices are JSON arrays even when returned by direct Python service calls; import preserves validated canonical numeric values across view changes (roundoff tolerance 1e-9 px, no geometry remapping). Native evaluation CameraFrame carries coordinate_space, layout_id and observation_epoch, in addition to existing generation/frame/source/origin/demand identity. Exact shared read rejects and retires a mismatched frame instead of attaching request-supplied identity headers to it. Capture per-view metadata carries the same qualifications and detector_input_eligible=false; ordinary legacy/physical frame and capture dictionaries unchanged. Inference refuses a frame with an evaluation origin, native/reference engine or native projection coordinate space; no production detector authority granted. Midblock export adds per-tick consecutive same-journey vehicle speed pair counts, peak deceleration and threshold-exceedance records (m/s²) plus braking_diagnostics summary. Thresholds 4.5 and 9 m/s² are diagnostic, not validated safety limits. Native warning tail is bounded to 256 KiB, retained in CI evidence; protocol remains private, no new signal permission.


### S04 native lease and publication validation

Native camera-release requests now include epoch, generation and owner token. Missing or retired generation is a harmless no-op (released=false); wrong owner of the current session is rejected. Client cleanup uses only a confirmed generation; lost start responses rely on lease expiry. Status reads also retire expired leases even if the watchdog callback is delayed. Native direct binary, shared exact observation and ZIP capture reads use the same owner-qualified frame validation (epoch, generation, tick, layout, original dimensions, view identity, origin, receive timestamp and cyclic demand digest). Failure retires the native session. The selected receiver cache rejects evaluation-only frames; live detector and production authority remain unchanged. Legacy exact frame requests reject a faulted simulation with 409. No new physical output or saved-region mutation.


### S04 semantic legacy rectangle preview and synthetic footprint evidence

POST /api/camera/simulation/native-evaluation/region/legacy-preview accepts exact epoch, generation, tick, source_id, legacy_layout_id, native layout_id and an ordered axis-aligned legacy rectangle. Native midblock only; validates both layouts and maps ordered crossing/curb/outer-route landmarks, not physical calibration. Output includes original and mapped polygon, actual landmarks, evaluation counts and false persistence/authority/parity flags. Slanted regions are rejected; existing saved zones never change. Capture ZIP adds synthetic_footprints.json: clipped full raster footprint half-open XYXY boxes for four views, not detector observations. Native exports add normalized_report_metrics using shared distribution shapes, completed and censored samples kept separate; no legacy metric parity. No change to live detector authority.

The same normalized report generator is now consumed by the existing opt-in legacy/protected benchmark evidence and native evaluation export; original legacy metrics and CSVs remain unchanged. Snapshot metadata cache publishes an atomic (snapshot, metadata) pair for overlapping diagnostic reads.

Offline `scripts/native_detector_evaluation.py --capture <zip>` scores palette components; optional `--model <trusted-existing-local.pt>` executes that explicit model on CPU through the existing box converter without creating a live inference service or updating any cache. Reports model SHA-256, mapped and unmapped classes, one-to-one IoU matching and limitations. No trained model available in this development environment; mock conversion regression only, no YOLO accuracy claim.


### S04 configurable synthetic midblock geometry

Native start/comparison geometry additionally accepts midblock_compact (80 m each road approach, 20 m walking extent, 4 m crossing) and midblock_wide (150 m each road approach, 25 m walking extent, 6 m crossing). Existing midblock defaults unchanged; only trusted presets, no arbitrary network upload or production camera calibration. Each generated network still undergoes existing protected link/conflict checks. Layout IDs remain geometry-specific and cross-layout profiles are rejected. Midblock export adds legacy_event_projection with observed body-centre crossing IDs at the actual crossing midpoint; existing normalized gate counts are unchanged. No equivalent blocked-motion queue, matched demand, or production metric parity claim. Internal region-only reads omit static lane copies and reuse the requested view result, with the full view API unchanged.

Native region draft now offers explicit legacy crossing preview using server-supplied legacy landmarks and layout identity. Capture ZIP adds SHA-256 integrity for scene and four images; offline detector qualification checks scene, capture metadata, observations, exclusions, exact mirrors and manifest before scoring. Old qualified archives without a hash manifest remain readable and report it absent. Hashes detect accidental mismatches, not authenticate capture origin. No actual trained model or live inference authority.

S04 adds a native legacy-inspired approach wait diagnostic using the unchanged shared blocked-motion predicate, with native slot speed, explicit .05/11 m vehicle displacement tolerance and 0.5 m / 0.1 m/s pedestrian entry/stationary thresholds. Reports completed and censored episodes separately and reconciles all samples against agent-seconds. Native acceleration/following and physical geometry differ; not exact legacy queue/wait parity and never a controller input. Rectangle preview additionally returns synthetic footprint centre counts in pixel-centre coordinates (not detector results); original anchor result preserved. Offline detector report adds class-specific precision/recall (undefined denominators null), qualifies archives before model loading. Native trials record interleaved same-tick full/light region-read timings; browser mock verifies preview button/identity. New CI pending.

S04 closure: production frontend regionCounts.ts uses bottom-centre ground contact, strict ray crossings and first matching region, not box centre. Retain prior centre diagnostic as diagnostic only; add layout-qualified ordered legacy quadrilateral preview (including slanted shapes via piecewise edge splitting), inverse-map each native view's bottom centre and count in original polygon; outside semantic domain explicit, no calibration, authority or saved-region writes. New POST /api/camera/simulation/native-evaluation/region/legacy-regions-preview accepts epoch/generation/tick/source_id/legacy_layout_id/layout_id/regions[{id,polygon}]. Offline detector CLI accepts --legacy-regions JSON with legacy_layout_id, native_layout_id and views mapping source IDs to ordered regions, reports qualified truth and palette/model assignments separately. Actual legacy benchmark normalized evidence now includes actual_legacy_wait: substep blocked/curb queue integral and completed/censored sampled episodes, without changing historical result. Native approach waits remain a different estimator. New CI pending.


## 0_5_75 — API_CONTRACTS addendum

POST /api/dataset/captures accepts optional expected_source_id (nonempty, max 160 chars) and expected_origin (upload or simulation) in addition to existing session_id/quality_tag/note. If the latest backend CameraFrame differs in either supplied identity, the operation rejects with CAMERA_NOT_CONNECTED, HTTP 409, before capture persistence. Existing clients omitting preflight fields remain supported. The frontend also checks the persisted response identity. Dataset training status now includes additive optional excluded_evaluation_count for explicitly detector_input_eligible=false reviewed captures; older captures without the flag preserve eligibility semantics. Standard error/request-ID envelopes remain unchanged. Native evaluation artifacts have no authority to act as real training holdouts. See PATCH_0_5_75.md.


## 0_5_76 — capture and evidence integrity addendum

POST /api/dataset/captures also rejects receiver age outside 0–5000 ms using CAMERA_NOT_CONNECTED/409 before file persistence; camera status stale semantics match. Source/mode guards and legacy request shape preserved. New capture records add optional content_sha256. GET /api/training/status adds optional dataset_integrity_sha256 (null for unmanaged/idle; canonical managed-build manifest digest after byte-level launch preflight). POST /api/training/start rejects stale/corrupt managed artifacts or missing newly marked manifest with DATASET_TRAINING_NOT_READY/409. Resolved relative path aliases cannot bypass an existing managed manifest. Full input verification occurs at admission, not each metadata-only status poll. See PATCH_0_5_76.md.


## Update 28B — legacy editor edge coordinates (candidate qualification)

The existing ordered legacy region preview request and response shape are retained. The assignment convention identifier remains `legacy_ui_bottom_center_first_match_semantic_v1`; additive `coordinate_mapping_contract: semantic_midblock_image_edges_v2` and `landmarks` identify corrected transform semantics. Accepted convex ordered editor polygons include 0..1280 and 0..720 inclusive, matching persisted CrosswalkService and SVG editor bounds. Legacy editor axes retain declared semantic road/crossing knots; native raster-centre landmarks convert to continuous image-edge coordinates by +0.5. Mirror edge points using width-x/height-y (not width-1-x/height-1-y); inverse-map each view's own box bottom-centre and assign first matching polygon using existing strict ray-crossing. Vertical mirrors change the per-view bottom anchor, and boundaries are not assumed mirror-invariant. Out-of-domain points remain explicit null, not clamped except sub-nanopixel knot roundoff. Native pixel-centre profile and rectangle preview contracts, saved data and production counting/control unchanged. Synthetic preview only; no calibration, detector or physical authority.


### Fake-only junction demonstration

POST /api/traffic/fake-junction-demo accepts scenario (nominal, missing_ack, rejected_ack, wrong_ack, late_ack, disconnect, manual_stop; default nominal) and strict boolean authorized (default false); unknown fields or scenario/authorization values return 422. It creates fresh existing FakeLightingDemo/FakeSpeakerDemo adapters with virtual time, performs only a bounded 1000ms fake lease, shuts both down and returns the existing success envelope with schema_version 1, exact scenario and authorization_requested, provenance illustrative/synthetic, time_basis virtual_ms, lease_ms, prototype_only true, physical_output_allowed false, audio_playback false, trace of actual fake adapter statuses/acknowledgments, and seven named boolean checks. All instances are disconnected on exit. No live signal, camera, physical output, persistence, audio, or network integration. Frontend JSON export contains the response report; no field measurements.


### Current synthetic detector control and stored experiment evidence

GET /api/camera/simulation/native-evaluation/detector-control uses the existing exact epoch/generation/tick capture contract. Creates a current four-view synthetic ZIP in the existing isolated capture service; qualifies its integrity, then executes the unchanged palette connected-components control and greedy IoU=.5 scorer per view. No retained archive, model checkpoint, live inference, dataset or control mutation. JSON includes support, truth, predictions, precision/recall (null for undefined denominator), measured per-view palette latency, total evaluation time excluding capture creation, capture digests and all false authority/holdout flags. Four mirrored views are correlated; IoU is a matching setting, not acceptance. Stale identity rejected by existing capture service. GET /api/traffic/experiments/{run_id}/evidence.zip reads a single stored result, checks identity and simulation-only scope, and exports experiment.json, existing samples.csv and manifest.json with SHA-256, sample counts, scenario, exporter version and explicit unavailable execution metadata. No change to existing CSV or stored schema. Not a full reproducibility manifest or evidence of endurance/field results.


## Experimental per-camera tracking (OT01–OT02, explicit opt-in)

Only when the backend starts with `MESH_EXPERIMENTAL_TRACKING=1`, `GET /api/inference/cameras/{source_id}` adds `experimental_tracking` alongside the unchanged raw `frame`, `error` and diagnostics. It does not replace detector boxes or existing selected-source tracking/flow. Standard success/error envelopes and request IDs remain unchanged. Without the opt-in the extra property is absent.

The additional object contains `enabled`, `experimental:true`, `algorithm:"ByteTrack"`, `authoritative:false`, `physical_output_allowed:false`, `supported_classes:["car","person"]`, `state` and `tracks`. State is `current`, `unavailable` or `expired`; the internal disabled projection is not an enabled API result. Current results also include source/model, exact observation identity, receive-based frame age and explicitly matched intersection ID (null if unmapped). Each bounded track has camera-local/class-prefixed `track_id`, original-image `box`, label, last observed timestamp, current observation identity and distinct `observed`, `predicted`, `missing` or `expired` state. Predicted boxes never become observed events or control evidence. A source's generation/retirement token, mode, image geometry, mapped junction or model change invalidates previous output. Errors report unavailable, not zero tracks as a claimed successful measurement. No cross-camera identity/association is implied.

Existing model load/load-latest/unload routes additionally retire experimental tracking state, including reload of the same model ID. The shared inference worker owns collection/scheduling; this endpoint adds no polling or camera-selection side effects. Optional dependency absence/failure must not block legacy inference/control. This feature is experimental software, not accuracy/performance qualification or a new physical signal capability.


## 0_6_5 experimental analytics and combined evidence

Opt-in camera tracking adds nullable `analytics` to the existing experimental object. Observed image trails are bounded; calibrated measurements use metres, km/h and seconds with `time_basis: pc_received_at_ms`, explicit calibration version/expiry and `uncertainty_basis: operator_declared_bounds`. Camera receive times are not capture times. Missing calibration/observations produce null measurements and explicit reasons, never assumed zero. Predicted paths carry a horizon (at most 2000 ms), expiry and uncertainty and never become observed events. Queue count/dwell/discharge require explicit role polygons; partial visibility is a lower bound. Physical queue length remains null; observed contact span is a different quantity. Same-junction mutual unique geometry/time association is advisory and ephemeral, retains local IDs, abstains on ambiguity and prohibits cross-junction matches. TTC/proximity and interpolated PET are advisory, not verified collision events or signal requests.

`MESH_TRACKING_CALIBRATIONS` optionally names a read-only startup JSON snapshot (256 KiB, 1–16 cameras). Schema 1 has `calibrations` entries with source_id, width/height, provenance, session_generation/source_epoch/mode_generation, version, valid_until_ms, 4–64 image_points/ground_points_m, max_reprojection_error_m/px, reference_uncertainty_m, intersection_id, coordinate_frame, nullable motion and roles. Motion explicitly declares position_uncertainty_m, clock_uncertainty_ms, max_interval_ms, max_speed_mps, prediction_horizon_ms, stopped_speed_mps, association_distance_m, association_max_skew_ms, conflict_distance_m, conflict_screen_m and conflict_max_uncertainty_m. Up to 32 roles have id, queue/waiting/walking/crossing role, convex polygon_m and complete_visibility. Invalid configuration fails unavailable. No automatic scale inference. Operators must revalidate after camera movement or backend restart: process-local counters may repeat, so bindings cannot detect every physical change. Declared uncertainty and fit residuals are not physical accuracy qualification. Without the experimental flag this file is not read.

`POST /api/evidence/exports` accepts JSON `{single_run_ids:[], network_run_ids:[], endurance_summary?:object}`. Select 1–8 unique stored runs total. It returns an application/zip attachment with no-store and X-Request-ID, metadata-only projected JSON/CSV, a SHA-256/byte-length manifest, metric availability and a report. Stored owners resolve IDs; arbitrary paths, symlink/junction redirects and nonfinite/unbounded data are rejected. Request budget is 1 MiB; each stored source 16 MiB; aggregate archive content 12 MiB; timeline 30,000 rows per run. Unknown runs preserve ATL-TRAFFIC-010/404. Invalid selection/data uses ATL-API-002/422; oversized request uses ATL-API-002/413. Optional uploaded endurance remains supplied_unverified, never evidence of a measured run. Missing resource/delay/emissions/endurance values stay null/unavailable. Camera images, model/dataset paths and arbitrary private fields are excluded. Existing single-run and network CSV/ZIP contracts are unchanged.

## Frontend analytics metadata

Traffic history points may include schema_version, session_generation, source_epoch, mode_generation, strategy and signal_profile. These are nullable for older records or missing observations. New flow events include schema_version. Existing history and flow endpoints, CSV formats and clear operations remain available. The frontend does not infer missing source, session or strategy attribution.


### Junction overview registry classification (0_7_0 corrective work)

`/api/traffic/network/overview` preserves registry source identity: `esp32` projects as `esp32_cam`, `simulation` as `simulation`, and unknown registry kinds as `other_source`. ESP summary counters exclude virtual/unknown profiles. Registry reachability is not observation or output confirmation. Unmapped selected frames do not qualify as junction observations or live significant events.

### FE05 controller telemetry archive

`GET /api/traffic/controller-telemetry` retains the existing current-session response and adds `current_session`, `retained_samples` and an `archive` object. Optional `session` (32 lowercase hexadecimal characters) selects exactly one retained backend session; `limit` remains 1–21,600. A missing/expired session returns empty samples and null cadence, never substitutes the current session. Archive metadata reports availability, global capacity, retained sample/session counts, up to 100 latest retained session summaries, and current-session write-failure indicators. Historical sample responses use `persistent: true` when archive storage was available; current-session responses continue to use `persistent: false` for the in-memory view. Monotonic timestamps must never be joined across sessions. Samples add source frame number/timestamp only when supplied by a qualified observation; policy mode and profile are separate. No physical execution/uptime is implied. Archive is metadata only and retention applies exclusively to this new store, not existing occupancy, flow, captures or labels.

### FE05 region lifecycle and source-scoped retrieval

The history and flow JSON/CSV GET endpoints accept optional exact `source_id`. This filter precedes time/feature filters and return limits; omission preserves the legacy all-source query. JSON responses add `source_scope` (selected source, retained count, matched-before-limit count, returned count, global record-count policy). Existing global status and CSV headers remain unchanged. This is query isolation, not access control or a new expiry rule.

New flow records add `visit_id`, `visit_quality`, `visit_entry_observed`, `visit_first_observed_ms`, `qualified_dwell_ms` and optional censor reason/last-observed fields. An observed entry and exit with no detected gap or changed region geometry qualify only as prototype region dwell. First-seen-inside visits and gaps are censored; historical unknown records are not promoted. `region_censor` is not a region exit or line crossing. Additive `summary.visit_lifecycle` reports qualified visits, censored/unknown exits, censor records and unmatched retained entries; unmatched is not proven loss. Existing raw dwell fields are preserved for compatibility. No physical traversal or continuous detection coverage is established.

### FE05 corrective 16B — lifecycle censor boundary

A region removed or retyped during an accepted same-scope tracker observation can produce `region_censor` with `censor_reason: region_removed_or_retyped`, the previous region ID/type and the last observed frame/time. This is an analytics-only right-censor, not a region exit, passage, or qualified dwell. Multiple retained terminal exit records for one scoped visit identity invalidate the qualified visit summary. Existing fields, saved records, source caps and response envelopes are unchanged.
