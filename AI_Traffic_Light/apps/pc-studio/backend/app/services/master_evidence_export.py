"""Bounded, privacy-minimised master evidence from existing stored experiments.

The exporter never runs an experiment, probes hardware, reads a supplied path, or
grants qualification. Digests establish content consistency, not authenticity.
"""
from __future__ import annotations

import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
import math
import re
from typing import Callable
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from app.core.project_version import PROJECT_VERSION
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError

MAX_RUNS = 8
MAX_BODY_BYTES = 1024 * 1024
MAX_SOURCE_NODES = 500_000
MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_EXPORT_BYTES = 12 * 1024 * 1024
MAX_TIMELINE_ROWS = 30_000
MODES = ("fixed", "adaptive", "cooperative", "pedestrian_aware_cooperative",
         "class_aware_cooperative", "emergency_baseline_cooperative", "emergency_priority_cooperative")
PHASES = frozenset({"vehicle_green", "vehicle_yellow", "all_red", "pedestrian_green",
    "pedestrian_flashing", "all_red_to_pedestrian", "all_red_to_vehicle",
    "Vehicle green", "Vehicle yellow", "All red", "Pedestrian green", "Pedestrian flashing"})
RUN_PATTERNS = {"single": re.compile(r"exp_[A-Za-z0-9][A-Za-z0-9_.-]{0,88}\Z"),
                "network": re.compile(r"netexp_[A-Za-z0-9_.-]{1,88}\Z")}


def stored_run_provider(service: object, run_id: str) -> dict:
    """Use the existing owner's ID/path mapping, with a bounded read for export.

    Reject redirected files before opening: exports never follow a run symlink
    into datasets, model files or other server directories.
    """
    path = service._run_path(run_id)
    try:
        root = service._storage_root
        if (root.is_symlink() or getattr(root, "is_junction", lambda: False)()
                or path.is_symlink() or getattr(path, "is_junction", lambda: False)()
                or path.resolve().parent != root.resolve()):
            raise ValueError("Stored experiment redirects outside its storage")
        with path.open("rb") as stream:
            content = stream.read(MAX_SOURCE_BYTES + 1)
        if len(content) > MAX_SOURCE_BYTES:
            raise ValueError("Stored experiment exceeds export input budget")
        return json.loads(content)
    except FileNotFoundError as exc:
        raise AppError(ErrorCode.TRAFFIC_EXPERIMENT_READ_FAILED,
                       "Stored experiment was not found.", status_code=404) from exc
    except OSError as exc:
        raise AppError(ErrorCode.TRAFFIC_EXPERIMENT_READ_FAILED, status_code=500) from exc


def _json(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def _bounded_tree(value: object, *, max_nodes: int = MAX_SOURCE_NODES) -> None:
    pending = [(value, 0)]
    nodes = 0
    while pending:
        item, depth = pending.pop()
        nodes += 1
        if nodes > max_nodes or depth > 16:
            raise ValueError("Evidence input exceeds nesting/item budget")
        if isinstance(item, dict):
            if len(item) > 256 or any(not isinstance(key, str) or len(key) > 256 for key in item):
                raise ValueError("Evidence input has invalid object keys")
            pending.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            if len(item) > MAX_TIMELINE_ROWS:
                raise ValueError("Evidence input list exceeds budget")
            pending.extend((child, depth + 1) for child in item)
        elif isinstance(item, str):
            if len(item) > 4096:
                raise ValueError("Evidence input string exceeds budget")
        elif item is not None and not isinstance(item, (bool, int, float)):
            raise ValueError("Evidence input is not JSON data")
        elif isinstance(item, (int, float)) and not isinstance(item, bool):
            if abs(item) > 1e18 or not math.isfinite(item):
                raise ValueError("Evidence contains invalid numeric data")


def _number(value: object) -> int | float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Evidence metric is not a finite number")
    if abs(value) > 1e18 or value < 0 or not math.isfinite(value):
        raise ValueError("Evidence metric exceeds numeric bounds")
    return value


def _at(value: dict, path: str) -> object:
    current: object = value
    for key in path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _metric_paths(kind: str) -> dict[str, str]:
    if kind == "network":
        return {**{key: unit for key, unit in (
            ("transfers_departed", "vehicles"), ("transfers_arrived", "vehicles"),
            ("corridor_completed", "vehicles"), ("corridor_completed_per_minute", "vehicles/min"),
            ("configured_link_travel_time_seconds", "seconds"),
            ("transfer_pipeline_average", "vehicles"), ("transfer_pipeline_peak", "vehicles"),
            ("total_vehicle_wait_seconds", "agent-seconds"),
            ("total_pedestrian_wait_seconds", "agent-seconds"),
            ("total_vehicle_queue_average", "vehicles"), ("total_vehicle_queue_p95", "vehicles"),
            ("total_vehicle_queue_peak", "vehicles"), ("total_pedestrian_queue_average", "pedestrians"),
            ("total_pedestrian_queue_p95", "pedestrians"), ("total_pedestrian_queue_peak", "pedestrians"),
            ("max_observed_pedestrian_wait_seconds", "seconds"))},
            **{"corridor_travel_time." + key: "seconds" for key in
               ("average_seconds", "median_seconds", "p95_seconds", "max_seconds", "total_seconds")}}
    paths = {}
    for role, count_unit in (("vehicle", "vehicles"), ("pedestrian", "pedestrians")):
        for key in ("count", "average_seconds", "median_seconds", "p95_seconds", "max_seconds", "total_seconds"):
            paths[f"waiting.{role}.{key}"] = count_unit if key == "count" else "seconds"
        for key, unit in (("sample_count", "samples"), ("average", count_unit), ("p95", count_unit),
                          ("max", count_unit), ("queue_seconds", "agent-seconds"),
                          ("occupied_seconds", "seconds"), ("occupied_share_percent", "percent")):
            paths[f"queues.{role}.{key}"] = unit
    paths.update({"queues.simultaneous_queue_seconds": "seconds", "queues.simultaneous_queue_share_percent": "percent",
        "throughput.vehicle_passages": "passages", "throughput.pedestrian_crossings": "crossings",
        "throughput.vehicle_per_minute": "passages/min", "throughput.pedestrian_per_minute": "crossings/min",
        "throughput.combined_services": "services", "throughput.combined_services_per_minute": "services/min",
        "throughput.vehicle_passages_per_green_minute": "passages/green-minute",
        "signal.phase_transitions": "transitions", "signal.cycles_completed": "cycles",
        "signal.clearance_time_seconds": "seconds", "signal.clearance_share_percent": "percent",
        "signal.rule_application_count": "applications", "signal.extension_seconds": "seconds",
        "signal.reduction_seconds": "seconds", "diagnostics.protected_overlap_seconds": "seconds"})
    return paths


def _phase(value: object) -> str | None:
    return value if isinstance(value, str) and value in PHASES else None


def _metric(root: dict, path: str, unit: str) -> dict:
    value = _number(_at(root, path))
    # Existing distributions use zero for an empty denominator. Preserve that
    # distinction here rather than presenting an unsupported average as measured.
    if path.startswith("corridor_travel_time.") and not path.endswith("total_seconds"):
        if _at(root, "corridor_travel_time.count") in (None, 0):
            value = None
    if path.startswith("waiting.") and path.rsplit(".", 1)[1] in {
        "average_seconds", "median_seconds", "p95_seconds", "max_seconds"
    } and _at(root, path.rsplit(".", 1)[0] + ".count") in (None, 0):
        value = None
    return {"value": value, "unit": unit, "status": "unavailable" if value is None else "available"}


def _timeline(row: dict, kind: str) -> dict:
    fields = ("vehicle_queue", "pedestrian_queue", "vehicle_passages", "pedestrian_crossings")
    if kind == "single":
        return {"t": _number(row.get("t")), "phase": _phase(row.get("phase")),
                "applied_phase": _phase(row.get("applied_phase")),
                **{key: _number(row.get(key)) for key in fields}}
    projected = {"t": _number(row.get("t"))}
    for role in ("source", "destination"):
        part = row.get(role, {})
        if not isinstance(part, dict):
            raise ValueError("Invalid network timeline role")
        projected[role] = {"phase": _phase(part.get("phase")),
            **{key: _number(part.get(key)) for key in
               ("vehicle_queue", "pedestrian_queue", "pedestrians_crossing", "vehicles_served")}}
    projected.update({key: _number(row.get(key)) for key in
                     ("pipeline_count", "transfers_departed", "transfers_arrived", "corridor_completed")})
    return projected


def _project_run(result: dict, run_id: str, kind: str) -> dict:
    if not isinstance(result, dict) or result.get("run_id") != run_id or result.get("prototype_only") is not True:
        raise ValueError("Stored experiment identity or simulation scope mismatch")
    _bounded_tree(result)
    source_bytes = _json(result)
    if len(source_bytes) > MAX_SOURCE_BYTES:
        raise ValueError("Stored experiment exceeds export input budget")
    scenario = result.get("scenario")
    if not isinstance(scenario, dict):
        raise ValueError("Stored scenario is missing")
    if kind == "network" and scenario.get("kind") != "two_intersection_network":
        raise ValueError("Stored network scenario scope mismatch")
    selected_scenario = {key: _number(scenario.get(key)) for key in
                         ("seed", "duration_seconds", "sample_interval_seconds", "movement_step_seconds",
                          "transfer_share_percent")}
    selected_scenario["kind"] = "two_intersection_network" if kind == "network" else "single_junction"
    for key, allowed in {"density": {"light", "normal", "busy"},
                         "demand_model": {"historical", "live_slots", "protected_slots"}}.items():
        selected_scenario[key] = scenario.get(key) if scenario.get(key) in allowed else None
    modes = {}
    rows = 0
    for mode in MODES if kind == "network" else MODES[:2]:
        part = result.get(mode)
        if part is None and mode not in MODES[:2]:
            continue
        if not isinstance(part, dict) or part.get("mode") != mode:
            raise ValueError("Stored experiment mode is invalid")
        metric_root = part.get("network_metrics" if kind == "network" else "metrics", {})
        if not isinstance(metric_root, dict):
            raise ValueError("Stored metrics are invalid")
        timeline = part.get("timeline", [])
        if not isinstance(timeline, list) or any(not isinstance(row, dict) for row in timeline):
            raise ValueError("Stored timeline is invalid")
        rows += len(timeline)
        if rows > MAX_TIMELINE_ROWS:
            raise ValueError("Stored experiment timeline exceeds budget")
        modes[mode] = {"metrics": {path: _metric(metric_root, path, unit)
                                   for path, unit in _metric_paths(kind).items()},
                       "timeline": [_timeline(row, kind) for row in timeline]}
    version = result.get("execution_version")
    execution_sha = result.get("execution_git_sha")
    return {"schema_version": 1, "run_id": run_id, "kind": kind,
        "evidence_class": "stored_synthetic_simulation", "prototype_only": True,
        "canonical_stored_json_sha256": sha256(source_bytes).hexdigest(),
        "reported_execution_version": version if isinstance(version, str) and re.fullmatch(r"\d+_\d+_\d+", version) else None,
        "reported_execution_git_sha": execution_sha if isinstance(execution_sha, str) and re.fullmatch(r"[0-9a-f]{40}", execution_sha) else None,
        "execution_metadata_verified": False, "created_at_ms": _number(result.get("created_at_ms")),
        "metric_contract": "stored_single_junction_metrics" if kind == "single" else "stored_network_metrics",
        "scenario": selected_scenario, "modes": modes}


def _project_endurance(summary: dict | None) -> dict:
    if summary is None:
        return {"status": "not_supplied", "evidence_class": "unavailable", "sources": []}
    if not isinstance(summary, dict) or summary.get("schema_version") != 1:
        raise ValueError("Unsupported endurance summary schema")
    _bounded_tree(summary, max_nodes=20_000)
    sources = summary.get("sources", [])
    if not isinstance(sources, list) or len(sources) > 32 or any(not isinstance(source, dict) for source in sources):
        raise ValueError("Invalid endurance source collection")
    projected_sources = []
    for index, source in enumerate(sources, 1):
        item = {"camera_ordinal": index}
        for key in ("samples", "connected_samples", "stale_or_disconnected_samples", "configuration_changes"):
            item[key] = _number(source.get(key))
        for key in ("fresh_frame_age_ms", "measured_fps", "frame_interval_ms", "observed_recovery_ms",
                    "backend_cpu_percent_one_core", "backend_rss_mib"):
            value = source.get(key)
            if value is None:
                item[key] = None
            elif not isinstance(value, dict):
                raise ValueError("Invalid endurance metric distribution")
            else:
                item[key] = {field: _number(value.get(field)) for field in ("samples", "min", "mean", "max")}
        projected_sources.append(item)
    declared = summary.get("provenance")
    return {"status": "supplied_unverified", "evidence_class": "unverified_supplied_summary",
        "claimed_provenance": declared if declared in ("measured", "synthetic", "synthetic_fixture") else None,
        "canonical_supplied_json_sha256": sha256(_json(summary)).hexdigest(),
        **{key: _number(summary.get(key)) for key in ("duration_requested_ms", "duration_observed_ms",
           "sampling_interval_requested_ms", "status_poll_successes", "status_poll_failures")},
        "raw_samples_verified": False, "sources": projected_sources}


def _csv(header: list[str], rows: list[list]) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def master_evidence_zip(single_run_ids: list[str], network_run_ids: list[str], *,
                        single_provider: Callable[[str], dict], network_provider: Callable[[str], dict],
                        endurance_summary: dict | None = None) -> bytes:
    if not isinstance(single_run_ids, list) or not isinstance(network_run_ids, list):
        raise ValueError("Run selections must be lists")
    if len(single_run_ids) + len(network_run_ids) > MAX_RUNS:
        raise ValueError("Select one to eight distinct stored experiments")
    selection = [("single", value) for value in single_run_ids] + [("network", value) for value in network_run_ids]
    if not 1 <= len(selection) <= MAX_RUNS or len(set((kind, str(value)) for kind, value in selection)) != len(selection):
        raise ValueError("Select one to eight distinct stored experiments")
    if any(not isinstance(value, str) or not RUN_PATTERNS[kind].fullmatch(value) for kind, value in selection):
        raise ValueError("Invalid stored experiment identifier")
    endurance = _project_endurance(endurance_summary)
    files = {}
    records = []
    total_bytes = 0
    for index, (kind, run_id) in enumerate(sorted(selection), 1):
        provider = single_provider if kind == "single" else network_provider
        projected = _project_run(provider(run_id), run_id, kind)
        name = f"runs/{index:03d}/snapshot.json"
        snapshot = _json(projected)
        total_bytes += len(snapshot)
        if total_bytes > MAX_EXPORT_BYTES:
            raise ValueError("Combined evidence exceeds export budget")
        files[name] = snapshot
        records.append({"run_id": run_id, "kind": kind, "path": name,
            "canonical_stored_json_sha256": projected["canonical_stored_json_sha256"]})
    metric_rows = []
    for record in records:
        projected = json.loads(files[record["path"]])
        for mode, data in projected["modes"].items():
            for path, metric in data["metrics"].items():
                metric_rows.append([record["kind"], record["run_id"], mode,
                    projected["metric_contract"], path, metric["value"], metric["unit"], metric["status"]])
    files["metrics.csv"] = _csv(["kind", "run_id", "mode", "metric_contract", "metric", "value", "unit", "status"], metric_rows)
    files["endurance.json"] = _json(endurance)
    files["report.json"] = _json({"schema_version": 1, "kind": "bounded_master_evidence",
        "exporter_version": PROJECT_VERSION, "experiments": records,
        "endurance_status": endurance["status"], "physical_output_allowed": False,
        "qualification": "not_granted", "metric_contracts_comparable": False,
        "not_supplied": ["field_validation", "emissions_measurement", "emissions_assumptions",
            "independent_execution_attestation", "trusted_reference_hardware_measurement"],
        "limitations": ["Stored synthetic experiments are not field traffic measurements.",
            "Missing metrics remain null; no observation, duration, speed or resource value is inferred.",
            "Different metric contracts and demand/geometry are not normalised or ranked by this export.",
            "Optional endurance summary is supplied unverified, even when its provenance claims measured.",
            "Source integrity digests do not independently authenticate execution or original file bytes.",
            "Free text, camera identifiers, IPs, hostnames, labels, paths, images and embeddings are excluded."]})
    if sum(map(len, files.values())) > MAX_EXPORT_BYTES:
        raise ValueError("Combined evidence exceeds export budget")
    manifest = {"schema_version": 1, "kind": "bounded_master_evidence_manifest",
        "sha256": {name: sha256(content).hexdigest() for name, content in sorted(files.items())},
        "bytes": {name: len(content) for name, content in sorted(files.items())},
        "qualification_granted": False, "physical_output_allowed": False}
    files["manifest.json"] = _json(manifest)
    if sum(map(len, files.values())) > MAX_EXPORT_BYTES:
        raise ValueError("Combined evidence exceeds export budget")
    output = BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100600 << 16
            archive.writestr(info, content)
    return output.getvalue()
