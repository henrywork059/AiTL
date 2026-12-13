"""HTTP translation for bounded metadata-only combined evidence exports."""
import json

from fastapi import APIRouter, Request, Response
from starlette.concurrency import run_in_threadpool

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.services.master_evidence_export import (
    MAX_BODY_BYTES, master_evidence_zip, stored_run_provider,
)
from app.services.network_simulation_experiments import network_simulation_experiment_service
from app.services.simulation_experiments import simulation_experiment_service

router = APIRouter()


@router.post("/exports")
async def export_evidence(request: Request) -> Response:
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BODY_BYTES:
            raise AppError(ErrorCode.INVALID_REQUEST, "Evidence request exceeds body budget.", status_code=413)
        body.extend(chunk)
    try:
        payload = json.loads(body)
        if not isinstance(payload, dict) or set(payload) - {"single_run_ids", "network_run_ids", "endurance_summary"}:
            raise ValueError("Invalid evidence request fields")
        archive = await run_in_threadpool(
            master_evidence_zip, payload.get("single_run_ids", []), payload.get("network_run_ids", []),
            single_provider=lambda run_id: stored_run_provider(simulation_experiment_service, run_id),
            network_provider=lambda run_id: stored_run_provider(network_simulation_experiment_service, run_id),
            endurance_summary=payload.get("endurance_summary"),
        )
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError) as exc:
        raise AppError(ErrorCode.INVALID_REQUEST, "Evidence selection, summary or stored data is invalid.",
                       status_code=422) from exc
    return Response(content=archive, media_type="application/zip", headers={
        "Cache-Control": "no-store", "X-Request-ID": request.state.request_id,
        "Content-Disposition": 'attachment; filename="mesh_master_evidence.zip"',
    })
