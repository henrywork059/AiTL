from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.core.exceptions import (
    AppError,
    app_error_handler,
    request_validation_error_handler,
    unhandled_exception_handler,
)
from app.core.logging_config import configure_logging, get_logger
from app.core.middleware import RequestContextMiddleware
from app.core.project_version import PROJECT_VERSION
from app.routes.camera import router as camera_router
from app.routes.camera_diagnostics import router as camera_diagnostics_router
from app.routes.crosswalks import router as crosswalks_router
from app.routes.dataset import router as dataset_router
from app.routes.experiments import router as experiments_router
from app.routes.evidence_exports import router as evidence_exports_router
from app.routes.health import router as health_router
from app.routes.inference import router as inference_router
from app.routes.logs import router as logs_router
from app.routes.mock import router as mock_router
from app.routes.models import router as models_router
from app.routes.settings import router as settings_router
from app.routes.smoke import router as smoke_router
from app.routes.template import router as template_router
from app.routes.traffic import router as traffic_router
from app.routes.training import router as training_router
from app.routes.zones import router as zones_router
from app.services.camera_frames import camera_frame_service
from app.services.native_evaluation import native_evaluation_service
from app.services.multi_camera_inference import multi_camera_inference_service
from app.services.remote_camera_manager import remote_camera_manager
from app.services.traffic_recorder import traffic_recorder_service

logger = get_logger(__name__)


@asynccontextmanager
async def app_lifespan(_: FastAPI):
    """Start and stop background prototype services with the FastAPI process."""
    traffic_recorder_service.start()
    multi_camera_inference_service.start()
    try:
        yield
    finally:
        multi_camera_inference_service.stop()
        remote_camera_manager.stop()
        traffic_recorder_service.stop()
        try:
            camera_frame_service.close_shadow()
        finally:
            native_evaluation_service.close()


def create_app() -> FastAPI:
    """Create and configure the PC Studio backend app."""
    configure_logging()

    app = FastAPI(title="AI Traffic Light PC Studio Backend", version=PROJECT_VERSION, lifespan=app_lifespan)

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID","X-Camera-Source","X-Frame-Number","X-Received-At-Ms",
                        "X-Observation-Origin","X-Simulation-Engine","X-Layout-ID",
                        "X-Observation-Epoch","X-Observation-Generation","X-Native-Generation",
                        "X-Detector-Input-Eligible","X-Observation-Kind","X-Coordinate-Space"],
    )

    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    app.include_router(health_router, tags=["health"])
    app.include_router(smoke_router, prefix="/api/smoke", tags=["smoke"])
    app.include_router(mock_router, prefix="/api/mock", tags=["mock"])
    app.include_router(camera_router, prefix="/api/camera", tags=["camera"])
    app.include_router(camera_diagnostics_router, prefix="/api/camera/diagnostics", tags=["camera diagnostics"])
    app.include_router(crosswalks_router, prefix="/api/crosswalks", tags=["crosswalks"])
    app.include_router(inference_router, prefix="/api/inference", tags=["inference"])
    app.include_router(zones_router, prefix="/api/zones", tags=["zones"])
    app.include_router(traffic_router, prefix="/api/traffic", tags=["traffic"])
    app.include_router(experiments_router, prefix="/api/traffic", tags=["traffic experiments"])
    app.include_router(evidence_exports_router, prefix="/api/evidence", tags=["evidence exports"])
    app.include_router(dataset_router, prefix="/api/dataset", tags=["dataset"])
    app.include_router(training_router, prefix="/api/training", tags=["training"])
    app.include_router(models_router, prefix="/api/models", tags=["models"])
    app.include_router(settings_router, prefix="/api/settings", tags=["settings"])
    app.include_router(logs_router, prefix="/api/logs", tags=["logs"])
    app.include_router(template_router, prefix="/api/template", tags=["template"])

    logger.info("PC Studio backend app created", extra={"version": PROJECT_VERSION})
    return app


app = create_app()
