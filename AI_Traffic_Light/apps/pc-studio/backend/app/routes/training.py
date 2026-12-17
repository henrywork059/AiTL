from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask
from app.services.runtime_settings import runtime_settings_service

from app.core.api_response import ok
from app.core.logging_config import get_logger
from app.models import TrainingStartRequest
from app.services.training import training_service

router = APIRouter()
logger = get_logger(__name__)


@router.get("/status")
def training_status(request: Request) -> dict:
    """Return optional Ultralytics availability, convergence history, and current run state."""
    data = training_service.status()
    logger.info("Training status returned", extra={"request_id": request.state.request_id, "status": data["status"]})
    return ok(data, request_id=request.state.request_id)


@router.post("/start")
def start_training(payload: TrainingStartRequest, request: Request) -> dict:
    """Validate and launch one real YOLO training job in a background thread."""
    data = training_service.start(
        dataset_yaml=payload.dataset_yaml,
        base_model=payload.base_model,
        epochs=payload.epochs,
        image_size=payload.image_size,
        batch=payload.batch,
        device=payload.device,
        patience=payload.patience,
    )
    logger.info(
        "Training start API accepted",
        extra={
            "request_id": request.state.request_id,
            "run_id": data["active_run_id"],
            "patience": payload.patience,
        },
    )
    return ok(data, request_id=request.state.request_id)


@router.get("/runtime-package/{run_id}")
def export_runtime_package(run_id: str, request: Request):
    archive = training_service.export_runtime(run_id, runtime_settings_service.get()["default_confidence"])
    def chunks():
        try:
            while chunk := archive.read(1024 * 1024):
                yield chunk
        finally:
            archive.close()
    return StreamingResponse(chunks(), media_type="application/zip", background=BackgroundTask(archive.close), headers={
        "Content-Disposition": 'attachment; filename="' + run_id + '-runtime.zip"', "Cache-Control": "no-store",
    })


@router.get("/functions")
def training_functions(request: Request) -> dict:
    """Return implemented training functions and remaining export work."""
    data = {
        "functions": [
            "select_dataset",
            "select_base_model",
            "set_training_parameters",
            "automatic_early_stopping",
            "view_convergence_history",
            "start_training_run",
            "view_training_logs",
            "export_runtime_package",
        ]
    }
    logger.info("Training functions returned", extra={"request_id": request.state.request_id})
    return ok(data, request_id=request.state.request_id)
