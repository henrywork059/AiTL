"""Export/stage/recover configuration through existing domain owners only.

Snapshots are independently consistent sections, not a cross-service transaction.
Camera credentials, transport sessions, runtime control state and user datasets are
excluded. No path from a supplied file is ever opened or written.
"""
from __future__ import annotations

from hashlib import sha256
import json
from time import time
from typing import Any

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.services.source_retention import source_retention_service
from app.services.runtime_settings import DEFAULT_SETTINGS, runtime_settings_service
from app.services.intersection_network import intersection_network_service
from app.services.crosswalks import crosswalk_service
from app.services.zones import zone_service
from app.services.signal_rules import signal_rules_service

MAX_CONFIGURATION_BYTES = 2 * 1024 * 1024


def configuration_sections() -> dict[str, dict[str, Any]]:
    return {"runtime": runtime_settings_service.get(), "junctions": intersection_network_service.get(),
            "crosswalks": crosswalk_service.get(), "zones": {"zones": zone_service.zones()},
            "signal_rules": signal_rules_service.get_config(), "retention": source_retention_service.get()}


def configuration_backup() -> dict[str, Any]:
    sections = configuration_sections()
    canonical = json.dumps(sections, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return {"schema_version": 1, "kind": "mesh_configuration_backup", "created_at_ms": int(time()*1000),
            "configuration_json": canonical.decode(), "content_sha256": sha256(canonical).hexdigest(),
            "consistency": "independent_section_snapshots", "physical_output_allowed": False,
            "excluded": ["camera_profiles_and_credentials", "runtime_sessions", "datasets", "labels", "models", "analytics", "outputs"]}


def recover_configuration(section: str, configuration: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    try:
        size = len(json.dumps([configuration, expected], allow_nan=False).encode())
    except (TypeError, ValueError) as exc:
        raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Recovery configuration must contain finite JSON values.", status_code=422) from exc
    if size > MAX_CONFIGURATION_BYTES:
        raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Configuration recovery exceeds the 2 MiB limit.", status_code=413)
    # Each owner validates and compares under its own mutation lock. Independent
    # sections are deliberately applied one at a time, never reported as atomic.
    if section == "runtime":
        if set(configuration) != set(DEFAULT_SETTINGS) or set(expected) != set(DEFAULT_SETTINGS):
            raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Recovery requires the full runtime settings section.", status_code=422)
        saved = runtime_settings_service.save(configuration, expected_settings=expected)
    elif section == "junctions":
        saved = intersection_network_service.save(configuration, expected_config=expected)
    elif section == "crosswalks":
        saved = crosswalk_service.save(configuration, expected_config=expected)
    elif section == "zones":
        if set(configuration) != {"zones"} or set(expected) != {"zones"}:
            raise AppError(ErrorCode.ZONE_SAVE_FAILED, "Recovery requires only the canonical zones collection.", status_code=422)
        for collection in (configuration["zones"], expected["zones"]):
            if not isinstance(collection, list) or any(not isinstance(zone, dict) for zone in collection):
                raise AppError(ErrorCode.ZONE_SAVE_FAILED, "Recovery zones must be a list of objects.", status_code=422)
        saved = {"zones": zone_service.save(configuration["zones"], expected_zones=expected["zones"])["zones"]}
    elif section == "retention":
        saved = source_retention_service.save(configuration, expected)
    elif section == "signal_rules":
        saved = signal_rules_service.save_config(configuration, expected_config=expected)
    else:
        raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Unsupported recovery section.", status_code=422)
    return {"section": section, "configuration": saved, "physical_output_allowed": False,
            "scope": "single_configuration_section", "saved_data_deleted": False}
