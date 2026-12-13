"""Deterministic metadata-only combined export, budgets and HTTP contracts."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/pc-studio/backend"))

from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.core.exceptions import AppError, app_error_handler
from app.core.middleware import RequestContextMiddleware
from app.routes import evidence_exports as route
from app.services import master_evidence_export as service


def fixture(run_id, network=False):
    key = "network_metrics" if network else "metrics"
    return {"run_id": run_id, "prototype_only": True, "created_at_ms": 123,
        "label": "SECRET http://camera.local/private/image.jpg", "scenario": {
            "seed": 42, "duration_seconds": 30, "sample_interval_seconds": 1,
            "density": "normal", "kind": "two_intersection_network" if network else "single_junction", "camera": "SECRET"},
        **{mode: {"mode": mode, key: {"total_vehicle_wait_seconds": 7,
            "corridor_travel_time": {"count": 0, "average_seconds": 0}},
            "timeline": [{"t": 1, "vehicle_queue": 0, "phase": "vehicle_green"}]}
           for mode in ("fixed", "adaptive")}}


def rejected(call):
    try:
        call()
    except (ValueError, TypeError):
        return
    raise AssertionError("Invalid evidence accepted")


def main():
    single = fixture("exp_fixture")
    network = fixture("netexp_fixture", True)
    def export(**kwargs):
        return service.master_evidence_zip([single["run_id"]], [network["run_id"]],
            single_provider=lambda _: single, network_provider=lambda _: network, **kwargs)
    summary = {"schema_version": 1, "provenance": "measured", "sources": [{
        "camera_id": "SECRET", "samples": 2, "measured_fps": {"samples": 2, "min": 3, "mean": 4, "max": 5}}]}
    archive = export(endurance_summary=summary)
    assert archive == export(endurance_summary=summary), "Archive must be deterministic"
    with ZipFile(BytesIO(archive)) as zipped:
        files = {name: zipped.read(name) for name in zipped.namelist()}
        manifest = json.loads(files["manifest.json"])
        assert set(manifest["sha256"]) == set(files) - {"manifest.json"}
        for name, digest in manifest["sha256"].items():
            assert digest == sha256(files[name]).hexdigest()
            assert manifest["bytes"][name] == len(files[name])
        assert all(name.endswith((".json", ".csv")) and ".." not in name for name in files)
        assert b"SECRET" not in b"".join(files.values())
        report = json.loads(files["report.json"])
        assert report["qualification"] == "not_granted" and report["physical_output_allowed"] is False
        endurance = json.loads(files["endurance.json"])
        assert endurance["status"] == "supplied_unverified" and not endurance["raw_samples_verified"]
        snapshots = [json.loads(content) for name, content in files.items() if name.endswith("snapshot.json")]
        net = next(item for item in snapshots if item["kind"] == "network")
        assert net["evidence_class"] == "stored_synthetic_simulation"
        assert net["reported_execution_git_sha"] is None
        metrics = net["modes"]["fixed"]["metrics"]
        assert metrics["total_vehicle_wait_seconds"]["value"] == 7
        assert metrics["total_vehicle_queue_peak"]["status"] == "unavailable"
        assert metrics["corridor_travel_time.average_seconds"]["value"] is None
    for value in ("../datasets/holdout", "exp_a/../../model.pt", "exp_a\\..\\x", "exp_\r\nx", "C:\\model.pt", {}, 1):
        rejected(lambda: service.master_evidence_zip([value], [], single_provider=lambda _: (_ for _ in ()).throw(AssertionError("provider called")), network_provider=lambda _: network))
    for selected in ([], ["exp_a"] * 2, [f"exp_{i}" for i in range(9)]):
        rejected(lambda: service.master_evidence_zip(selected, [], single_provider=lambda _: single, network_provider=lambda _: network))
    for value in (float("nan"), float("inf"), -1, True):
        broken = deepcopy(network)
        broken["fixed"]["network_metrics"]["total_vehicle_wait_seconds"] = value
        rejected(lambda: service.master_evidence_zip([], ["netexp_fixture"], single_provider=lambda _: single, network_provider=lambda _: broken))
    for change in ({"run_id": "netexp_wrong"}, {"prototype_only": False}, {"scenario": {"kind": "live"}}):
        broken = {**network, **change}
        rejected(lambda: service.master_evidence_zip([], ["netexp_fixture"], single_provider=lambda _: single, network_provider=lambda _: broken))
    rejected(lambda: export(endurance_summary={"schema_version": 1, "sources": [{}] * 33}))
    deep = {}
    for _ in range(20):
        deep = {"child": deep}
    rejected(lambda: export(endurance_summary={"schema_version": 1, "extra": deep}))
    with patch.object(service, "MAX_EXPORT_BYTES", 10):
        rejected(export)
    with patch.object(service, "MAX_TIMELINE_ROWS", 1):
        rejected(export)

    app = FastAPI()
    app.add_middleware(RequestContextMiddleware)
    app.add_exception_handler(AppError, app_error_handler)
    app.include_router(route.router, prefix="/api/evidence")
    with TemporaryDirectory(prefix="mesh-master-evidence-") as temporary:
        storage = Path(temporary)
        (storage / "netexp_fixture.json").write_text(json.dumps(network), encoding="utf-8")
        owner = SimpleNamespace(_storage_root=storage, _run_path=lambda run_id: storage / f"{run_id}.json")
        with patch.object(route, "network_simulation_experiment_service", owner), TestClient(app) as client:
            response = client.post("/api/evidence/exports", json={"network_run_ids": ["netexp_fixture"]})
            assert response.status_code == 200 and response.headers["content-type"] == "application/zip"
            assert response.headers["x-request-id"] and response.headers["cache-control"] == "no-store"
            assert ZipFile(BytesIO(response.content)).testzip() is None
            bad_bodies = ({}, {"network_run_ids": ["../holdout"]}, {"server_path": "/model.pt"},
                          {"network_run_ids": None}, {"network_run_ids": ["netexp_fixture"], "endurance_summary": {"schema_version": 1, "sources": [{"samples": float("nan")}]} })
            for body in bad_bodies:
                response = client.post("/api/evidence/exports", content=json.dumps(body), headers={"content-type": "application/json"})
                assert response.status_code == 422, response.text
                assert response.json()["meta"]["request_id"] == response.headers["x-request-id"]
                assert response.json()["error"]["code"] == "ATL-API-002"
            for content, status in ((b"x" * (service.MAX_BODY_BYTES + 1), 413), (b"{", 422), (b"\xff", 422)):
                response = client.post("/api/evidence/exports", content=content)
                assert response.status_code == status
                assert response.json()["meta"]["request_id"] == response.headers["x-request-id"]
            response = client.post("/api/evidence/exports", json={"network_run_ids": ["netexp_missing"]})
            assert response.status_code == 404 and response.json()["meta"]["request_id"]
            with patch.object(service, "MAX_SOURCE_BYTES", 10):
                response = client.post("/api/evidence/exports", json={"network_run_ids": ["netexp_fixture"]})
                assert response.status_code == 422
            outside = storage / "other"
            outside.mkdir()
            (outside / "netexp_fixture.json").write_text("{}", encoding="utf-8")
            redirected = SimpleNamespace(_storage_root=storage, _run_path=lambda _: outside / "netexp_fixture.json")
            rejected(lambda: service.stored_run_provider(redirected, "netexp_fixture"))
    main_source = (ROOT / "apps/pc-studio/backend/app/main.py").read_text(encoding="utf-8")
    assert 'include_router(evidence_exports_router, prefix="/api/evidence"' in main_source
    print("[PASS] Combined evidence integrity, privacy, unavailable support, budgets and FastAPI request IDs")


if __name__ == "__main__":
    main()
