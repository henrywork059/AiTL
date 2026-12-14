# Data Format

This document describes important data semantics and representative runtime/API shapes. Root `VERSION` defines the active candidate; API request/response envelopes belong in `API_CONTRACTS.md`.

## Experimental observation semantics

For optional tracking, keep observed and predicted paths distinct. Calibrated estimates require explicit valid source/session/mode-scoped calibration and declared uncertainty; receive timestamps are not capture timestamps. Unavailable measurements remain null, not zero. Physical queue length remains null; observed contact span is distinct. Same-junction association is ephemeral and advisory; never infer persistent identity or cross-intersection tracking. Combined experiment evidence is bounded metadata, with supplied endurance unverified. See [the current API contract](API_CONTRACTS.md#0_6_5-experimental-analytics-and-combined-evidence) for exact fields. No persisted schema change is implied.

## Detection result

Bounding boxes remain in original image coordinates, not display coordinates.

```json
{
  "frame_id": "cam01_000001",
  "source_id": "cam01",
  "image_width": 1280,
  "image_height": 720,
  "timestamp_ms": 0,
  "detections": [
    {
      "id": "det_001",
      "class_id": 0,
      "class_name": "person",
      "confidence": 0.92,
      "box_xyxy": [120, 80, 260, 420],
      "track_id": "trk_a1b2c3_00007",
      "track_age_frames": 12
    }
  ]
}
```

`class_name` should preserve the active detector/source label. Do not silently relabel synthetic/manual information as AI detection.

## Zone format

```json
{
  "zones": [
    {
      "id": "entrance_region",
      "type": "counting_region",
      "label": "Entrance analytics region",
      "polygon": [[60, 420], [360, 420], [360, 680], [60, 680]]
    }
  ]
}
```

Supported types are `pedestrian_waiting`, `crossing`, `vehicle_queue`, `counting_region`, `counting_line`, and `ignore`. Polygon types use 3–32 points. A `counting_line` uses exactly two distinct points in the same 1280×720 reference coordinate system. `counting_region` and `counting_line` are analytics-only unless a future patch explicitly changes their semantics.

Counting-line example:

```json
{
  "id": "eastbound_flow",
  "type": "counting_line",
  "label": "Eastbound flow line",
  "polygon": [[500, 180], [500, 620]]
}
```

## Traffic-state observation fields

A detection-backed traffic state may include sampled totals, per-region occupancy, and per-zone/per-class observations:

```json
{
  "phase": "vehicle_green",
  "pedestrians_total": 4,
  "vehicles_total": 7,
  "evaluated_at_ms": 1786780000000,
  "source_timestamp_ms": 1786779999500,
  "region_counts": {
    "entrance_region": {
      "pedestrians": 2,
      "vehicles": 3,
      "total": 5
    }
  },
  "zone_class_counts": {
    "vehicle_queue_east": {
      "car": 4,
      "bus": 1
    },
    "pedestrian_waiting_west": {
      "person": 3
    }
  }
}
```

`zone_class_counts` is a **per-frame observation** used by ranked scenario conditions. It is not unique passage/throughput.

## Observation provenance

V025 network/explanation enrichment attaches a provenance label to live traffic state:

```json
{
  "intersection_id": "intersection_main",
  "observation_provenance": "simulation"
}
```

Expected provenance values are:

- `ai_detection` — based on the active detection/inference path;
- `simulation` — synthetic simulator observations;
- `manual_test` — explicit Test-mode/manual input context where used;
- `unavailable` — no qualifying observation source.

Provenance is descriptive evidence metadata. It must not be used to make an unsupported detector-capability claim.

## Intersection/network configuration

Runtime topology is stored in local `config/intersections.json` (unless overridden) and is configuration/user data, not patch content. Verify actual Git exclude behavior; being untracked is not a guarantee of being ignored.

Representative normalized shape:

```json
{
  "active_intersection_id": "intersection_main",
  "intersections": [
    {
      "id": "intersection_main",
      "label": "Main model junction",
      "enabled": true,
      "source_ids": ["camera_main"],
      "zone_ids": [],
      "signal_profile": "normal"
    },
    {
      "id": "intersection_b",
      "label": "Downstream model junction",
      "enabled": true,
      "source_ids": ["camera_b"],
      "zone_ids": [],
      "signal_profile": "normal"
    }
  ],
  "links": [
    {
      "id": "main_to_b",
      "source_intersection_id": "intersection_main",
      "destination_intersection_id": "intersection_b",
      "source_approach": "eastbound",
      "destination_approach": "westbound",
      "enabled": true,
      "travel_time_seconds": 8.0
    }
  ]
}
```

A live/configured link is a directed topology/configuration relationship. It is **not** an observed vehicle-transfer record, measured travel time, or live cooperative-control action. V027 network experiments may explicitly generate synthetic transfer, predicted-arrival, and cooperation events over one selected link; those events remain simulator evidence.

## Structured live decision context

`GET /api/traffic/state` may include a non-controlling explanation projection:

```json
{
  "decision_context": {
    "decision_id": "decision-...",
    "intersection_id": "intersection_main",
    "trigger_category": "ranked_scenario",
    "scenario": {
      "id": "heavy_vehicle_queue",
      "label": "Heavy vehicle queue",
      "rank": 1
    },
    "requested_service": "vehicle",
    "pedestrian_context": {},
    "vehicle_context": {},
    "neighbour_context": {},
    "emergency_context": {
      "active": false
    },
    "explanation": "..."
  }
}
```

Exact fields may be extended by the API model, but semantics remain:

- explanation context does not control the signal;
- neighbour context does not imply cooperation is active;
- live `decision_context.emergency_context` remains inactive unless the live path gains a compatible emergency source; V029 emergency evidence exists only inside the isolated network experiment and must not be projected into live perception;
- live `decision_context.requested_service` is populated only from an explicit active `signal_policy.service_request` lifecycle object. A legacy `signal_policy.pending_request` flag by itself is treated as descriptive/stale-capable state and is not promoted to a causal service decision.
- the persisted signal-rule event history remains distinct from the live explanation projection.

## V027 network experiment transfer and cooperation format

Stored network experiments use `netexp_*.json` under ignored `outputs/simulation_experiments/`.

A representative synthetic transfer event remains:

```json
{
  "vehicle_id": "src_0007",
  "class_name": "car",
  "departed_at_s": 41.5,
  "scheduled_arrival_s": 49.0,
  "arrived_at_s": 49.0
}
```

For an arrived transfer, `arrived_at_s - departed_at_s` equals the configured link travel time in simulator time. This is not a measured road travel-time observation.

The scenario keeps the deterministic arrival-plan count summary and SHA-256 fingerprint. Fixed, Independent Adaptive, and Cooperative Adaptive receive the same seeded exogenous demand plan; policy-dependent upstream discharge may still change transfer departure/arrival timing.

A representative V027 cooperation event is:

```json
{
  "coordination_id": "coord_intersection_a_intersection_b_44000",
  "t": 44.0,
  "link_id": "a_to_b",
  "source_intersection_id": "intersection_a",
  "destination_intersection_id": "intersection_b",
  "provenance": "synthetic_predicted_arrivals",
  "destination_phase_before": "vehicle_green",
  "destination_phase_key_before": "vehicle_green",
  "incoming_vehicle_count": 2,
  "earliest_arrival_eta_seconds": 5.0,
  "action": "extend_vehicle_green",
  "applied": true,
  "reason": "extended downstream vehicle green for predicted upstream arrivals",
  "timing_delta_seconds": 3.0
}
```

Possible cooperation actions include:

- `extend_vehicle_green`;
- `vehicle_green_already_sufficient`;
- `request_protected_vehicle_progression`;
- `vehicle_progression_pending`;
- `protect_pedestrian_service`;
- `none`/`unsupported` where applicable.

A Cooperative result includes:

```json
{
  "cooperative_control_active": true,
  "coordination_provenance": "synthetic_predicted_arrivals",
  "network_metrics": {
    "coordination": {
      "evaluations": 600,
      "triggered": 42,
      "applied": 9,
      "green_extensions": 5,
      "protected_progression_requests": 4,
      "pedestrian_service_protections": 3,
      "timing_seconds_added": 13.0,
      "timing_seconds_reduced": 8.0,
      "lookahead_seconds": 12.0,
      "max_extension_seconds": 5.0,
      "min_incoming_vehicles": 1
    }
  },
  "coordination_events": []
}
```

The numbers above are format examples, not expected benchmark results.

`corridor_travel_time` remains end-to-end simulated corridor time from original upstream external arrival to downstream service and can include upstream wait + configured link travel + downstream wait.

The network timeline records both intersections, transfer pipeline counts, and Cooperative coordination snapshot where active. These are isolated synthetic experiment values, not live occupancy/flow events or AI-detected cross-intersection identity.

## Traffic history sample

Runtime occupancy history uses JSON Lines under `outputs/traffic_history/history.jsonl`. Each line is one sampled detection-backed state:

```json
{"recorded_at_ms":1786780000000,"source_timestamp_ms":1786779999500,"source_frame_number":42,"phase":"vehicle_green","decision":"hold_vehicle_green","pedestrians":4,"vehicles":7,"region_counts":{"entrance_region":{"pedestrians":2,"vehicles":3,"total":5}}}
```

History files are runtime/user data and are not source-patch content.

## Flow event format

Track-derived runtime events are JSON Lines under `outputs/traffic_flow/events.jsonl`. Example passage:

```json
{"event_id":"trk_a1b2c3_00007:line:eastbound_flow","event_type":"line_crossing","timestamp_ms":1786780005000,"source_frame_number":52,"track_id":"trk_a1b2c3_00007","class_name":"car","line_id":"eastbound_flow","line_label":"Eastbound flow line","direction":"left_to_right","x":505.3,"y":402.1}
```

A completed region exit may additionally contain `region_id`, `region_label`, `region_type`, and `dwell_ms`.

## Counting/data semantics

- **Occupancy** — sampled detections currently present; never sum samples and call the result throughput.
- **Zone/class observation** — per-frame detector-class count inside one configured polygon.
- **Unique passage** — one prototype track crossing one configured counting line, deduplicated according to current tracker/session logic.
- **Region dwell** — starts on track entry/first observation inside and finalizes on exit.
- **Simulation telemetry** — generated by the isolated numeric simulator/controller and separate from live occupancy/flow history.
- **Network link** — configured directed metadata; V027 network experiments may generate explicit synthetic transfer and cooperation evidence over it, but live topology is still not observed flow.

Track IDs are lightweight centroid/IoU prototype identities; heavy occlusion/crowding can cause loss/swaps.

## Coordinate rule

Always keep these coordinate spaces separate:

```text
1. Original image coordinates
2. Model input coordinates
3. 1280×720 zone reference coordinates
4. GUI display/canvas coordinates
```

Detection centres are scaled into zone-reference space for membership. Display scaling is presentation-only.

## Runtime-data rule

Do not package runtime/user data such as `config/intersections.json`, zone/settings/signal config, histories, datasets, trained models, or experiment results in changed-files source patches. See [RUNTIME_STATE_GUIDE](RUNTIME_STATE_GUIDE.md) for verified path owners, environment precedence, test isolation and actual Git ignore limitations.

## V028 pedestrian-aware network evidence

Pedestrian-aware network events are synthetic experiment records, for example:

```json
{
  "pedestrian_awareness_id": "pedaware_B_42500",
  "t": 42.5,
  "intersection_id": "B",
  "provenance": "synthetic_pedestrian_demand",
  "waiting_count": 3,
  "oldest_wait_seconds": 31.0,
  "crossing_count": 0,
  "action": "request_pedestrian_service",
  "applied": true,
  "timing_delta_seconds": -2.5
}
```

When a synthetic pedestrian is served, V028 retains simulated crossing occupancy until `pedestrian_crossing_clearance_seconds` elapses. `crossing_count` is therefore simulator state, not live track-derived unique crossing throughput. Starvation-prevention and clearance actions remain bounded by the protected controller timing configuration.

## V029 simulated emergency event and evidence

The network experiment uses an explicit configured event object rather than a detector output:

```json
{
  "event_id": "emergency_29029_45000",
  "event_type": "emergency_vehicle_priority_request",
  "vehicle_id": "emergency_vehicle_29029_45000",
  "vehicle_type": "ambulance",
  "class_name": "emergency",
  "active_at_s": 45.0,
  "source_intersection_id": "A",
  "source_approach": "eastbound_out",
  "destination_intersection_id": "B",
  "destination_approach": "westbound_in",
  "link_id": "A_to_B",
  "provenance": "simulated_configured_emergency_event",
  "confidence": null,
  "detector_claimed": false
}
```

The generic `class_name: emergency` is simulator state. `vehicle_type` is configured context, not an AI classification.

Lifecycle records use `event_type` values such as `activated`, `source_departed`, `destination_arrived`, `cleared`, and `recovery`. Priority records contain role, intersection/link, phase before advisory, ETA, `decision: grant | deny | defer`, action, applied flag, reason, timing delta, and the same explicit simulation provenance.

`network_metrics.emergency` records completion/status, source/destination wait, total simulated emergency travel time, priority evaluation/grant/denial/application counts, downstream preparation count, and timing seconds added/reduced. Wait/travel fields are `null` when the corresponding lifecycle point did not occur before the experiment ended.

The matched baseline and priority modes receive the same emergency-event object. This is required for a policy comparison; do not compare a run with an emergency vehicle against a run without one and call the difference a priority effect.

## V030 vehicle-class-aware network evidence

Regular simulator taxonomy is:

```text
car | bus | truck | motorcycle | bicycle | other
```

`emergency` remains a separate V029 special simulator class. Unknown/unmapped regular labels normalize to `other`.

The arrival-plan snapshot now contains class counts such as:

```json
{
  "source_vehicle_class_counts": {"car": 22, "bus": 5, "truck": 4, "motorcycle": 3, "bicycle": 2, "other": 1},
  "source_transfer_candidate_class_counts": {"car": 15, "bus": 3, "truck": 3},
  "destination_vehicle_class_counts": {"car": 12, "bus": 2, "truck": 2}
}
```

Counts are format examples, not expected benchmark values.

Per-intersection `metrics.vehicle_classes.<class>` records `external_arrivals`, `transfer_arrivals`, `served`, wait distribution, and sampled queue distribution. Network `network_metrics.vehicle_classes.<class>` aggregates both intersections.

Representative class-priority event:

```json
{
  "vehicle_class_priority_id": "classprio_B_44000",
  "t": 44.0,
  "role": "destination",
  "intersection_id": "B",
  "class_name": "bus",
  "waiting_count": 2,
  "oldest_wait_seconds": 11.5,
  "priority_weight": 2.0,
  "weighted_waiting": 4.0,
  "provenance": "synthetic_vehicle_class_demand",
  "phase_before": "vehicle_green",
  "action": "extend_vehicle_green_for_class",
  "applied": true,
  "timing_delta_seconds": 3.0,
  "reason": "extended bounded vehicle green for configured bus demand"
}
```

Possible class actions include `extend_vehicle_green_for_class`, `request_protected_vehicle_service_for_class`, `protect_pedestrian_service`, `neutral_class_weight`, pending/bounded variants, or `none`. These are simulator policy records and must not be interpreted as live AI classification or real transit/freight priority.

## V031 normalized decision-evidence format

New V031 network experiment results persist an additive `decision_evidence` object. Detailed mode-specific histories remain present and authoritative for drill-down.

Top-level normalized shape:

```json
{
  "schema_version": 1,
  "record_count": 3,
  "applied_count": 2,
  "categories": {
    "scenario": 1,
    "cooperation": 1,
    "emergency_priority": 1
  },
  "decisions": {
    "grant": 2,
    "deny": 1
  },
  "records": []
}
```

Representative record:

```json
{
  "evidence_id": "evidence_cooperative_cooperation_B_coord_A_B_5000_coordination_events_0_",
  "mode": "cooperative",
  "t_seconds": 5.0,
  "trigger_category": "cooperation",
  "trigger_id": "coord_A_B_5000",
  "intersection_id": "B",
  "source_intersection_id": "A",
  "destination_intersection_id": "B",
  "link_id": "A_to_B",
  "decision": "grant",
  "action": "extend_vehicle_green",
  "applied": true,
  "phase_before": "vehicle_green",
  "phase_key_before": "vehicle_green",
  "timing": {
    "delta_seconds": 2.0,
    "previous_duration_seconds": 12.0,
    "effective_duration_seconds": 14.0
  },
  "context": {
    "local": {},
    "neighbour": {
      "incoming_vehicle_count": 2,
      "earliest_arrival_eta_seconds": 6.0
    },
    "pedestrian": {"protected": false},
    "vehicle_class": {},
    "emergency": {},
    "arbitration": {
      "owner": "network_cooperation",
      "priority": 500,
      "conflict": false,
      "candidates": [{"owner": "network_cooperation", "priority": 500}]
    }
  },
  "provenance": "synthetic_predicted_arrivals",
  "reason": "predicted arrivals",
  "explanation": "Neighbour cooperation extend_vehicle_green; predicted arrivals",
  "source_ref": "cooperative.coordination_events[0]",
  "prototype_only": true
}
```

The exact evidence-ID suffix is an implementation detail; callers should treat `evidence_id` as opaque/stable within equivalent runs rather than parse it for meaning.

Trigger categories are `scenario`, `cooperation`, `pedestrian`, `vehicle_class`, `emergency_priority`, and `emergency_lifecycle`. Normalized decisions are `grant`, `deny`, `defer`, or `observe` according to the source event semantics.
For repaired V031 runs, cooperation, pedestrian-awareness, vehicle-class, and emergency-priority detailed events retain previous/effective duration as well as delta, so normalized timing can reconstruct before/after values. Historical pre-repair V031/V030 source events may still project `null` for values that were never stored. Pedestrian `pedestrian_service_pending` and `pedestrian_request_queued` map to `defer`.

Repaired V031 uses explicit overlay arbitration rather than only a pedestrian-specific lock. Priority is:

```text
incident_hold > pedestrian_crossing > emergency_priority > pedestrian_max_wait > vehicle_class_priority > network_cooperation
```

Only the winning higher-level overlay may mutate timing for that intersection/tick. Lower-priority triggered layers emit defer/protection evidence with zero timing delta. Active crossing protection therefore outranks simulated emergency priority; simulated emergency priority outranks pedestrian max-wait; pedestrian max-wait outranks ordinary class/cooperation. Ranked scenarios remain the lower-level controller base policy and are evaluated once per tick.

Mode results include transition-oriented `policy_arbitration_events`, `network_metrics.policy_arbitration`, and timeline `policy_arbitration` snapshots. Normalized cooperation/pedestrian/class/emergency records include `context.arbitration` when generated by the repaired runtime. The arbitration context is explanatory simulator evidence, not a second physical/live controller.

Repaired benchmark signal snapshots also expose a protected-service lifecycle object:

```json
{
  "pending_request": "pedestrian",
  "service_request": {
    "active": true,
    "request_id": "svc_pedestrian_1_31000",
    "service": "pedestrian",
    "source": "pedestrian_max_wait",
    "priority": 700,
    "reason": "pedestrian wait reached the configured maximum",
    "started_at_s": 31.0
  }
}
```

Lower-priority opposite requests are suppressed and the lifecycle clears when the requested protected service begins.

Individual normalized records intentionally omit the random experiment `run_id`; the enclosing experiment identifies the run. This prevents volatile metadata from breaking same-seed repeatability comparisons.

For V031+ runs, each simulated intersection may also contain `scenario_evidence_events`. These store a ranked winner/active-rule snapshot, phase, reason/action, local observations, and available base/effective timing when the active scenario changes for a protected phase. Pre-V031 stored runs cannot retroactively recover scenario observation snapshots that were never persisted.

`source_ref` points to the detailed source record (for example `class_aware_cooperative.vehicle_class_priority_events[4]`). The detailed histories are preserved to avoid making the compact normalized projection the only evidence source.


## 0_5_76 — capture and evidence integrity addendum

New captures include content_sha256, SHA-256 of exact saved bytes. Previously saved capture metadata remains valid without it. Managed yolo/manifest.json adds artifact_sha256 keyed by generated relative YAML/image/label paths; source signature includes origin/source ID/content digest/coordinate identity, split membership, labels and class schema checked before optional training. New generated data.yaml first line # aitl-managed-yolo-v1 identifies managed configuration even when manifest missing. Historical manifests lacking hashes need explicit rebuild, not rewriting original captures. Verification is not authentication or continuous tamper protection. Managed training status retains dataset_integrity_sha256 for the current run.
