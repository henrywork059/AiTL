from fastapi import APIRouter, Request

from app.core.api_response import ok
from app.core.logging_config import get_logger
from app.models import RuntimeSettingsRequest, ConfigurationRecoveryRequest, SourceRetentionRequest
from app.services.configuration_recovery import configuration_backup, recover_configuration
from app.services.runtime_settings import runtime_settings_service

router = APIRouter()
logger = get_logger(__name__)


@router.get("/summary")
def settings_summary(request: Request) -> dict:
    """Return implemented settings groups."""
    data = {
        "groups": ["viewer", "inference", "training", "debug_logging"],
        "status": "ready",
        "runtime": runtime_settings_service.get(),
    }
    logger.info("Settings summary returned", extra={"request_id": request.state.request_id})
    return ok(data, request_id=request.state.request_id)


@router.get("/runtime")
def runtime_settings(request: Request) -> dict:
    data = runtime_settings_service.get()
    logger.info("Runtime settings returned", extra={"request_id": request.state.request_id})
    return ok(data, request_id=request.state.request_id)


@router.put("/runtime")
def save_runtime_settings(payload: RuntimeSettingsRequest, request: Request) -> dict:
    data = runtime_settings_service.save(payload.model_dump(exclude={"expected_settings"}), expected_settings=payload.expected_settings)
    logger.info("Runtime settings API updated", extra={"request_id": request.state.request_id})
    return ok(data, request_id=request.state.request_id)


@router.get("/configuration-backup")
def export_configuration_backup(request: Request) -> dict:
    return ok(configuration_backup(), request_id=request.state.request_id)


@router.post("/configuration-recovery")
def restore_configuration_section(payload: ConfigurationRecoveryRequest, request: Request) -> dict:
    data = recover_configuration(payload.section, payload.configuration, payload.expected_configuration)
    logger.info("Configuration section recovered", extra={"request_id": request.state.request_id, "section": payload.section})
    return ok(data, request_id=request.state.request_id)


@router.get("/source-retention")
def source_retention(request: Request) -> dict:
    from app.services.source_retention import source_retention_service
    return ok(source_retention_service.get(), request_id=request.state.request_id)


@router.put("/source-retention")
def save_source_retention(payload: SourceRetentionRequest, request: Request) -> dict:
    from app.services.source_retention import source_retention_service
    return ok(source_retention_service.save(payload.configuration, payload.expected_configuration), request_id=request.state.request_id)


@router.post("/source-retention/apply")
def apply_source_retention(payload: SourceRetentionRequest, request: Request) -> dict:
    from app.services.source_retention import source_retention_service
    return ok(source_retention_service.apply(payload.configuration, payload.expected_configuration), request_id=request.state.request_id)
