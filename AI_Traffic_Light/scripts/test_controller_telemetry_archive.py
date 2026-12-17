"""Offline archive regression: synthetic records, no real camera or runtime files."""
from pathlib import Path
from contextlib import closing
import sqlite3
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "pc-studio" / "backend"))
from app.services.controller_telemetry import ControllerTelemetry
from app.services.controller_telemetry_archive import ControllerTelemetryArchive


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory) / "telemetry.sqlite3"
        state = {"data_source": "simulation_signal+live_zone_evaluation",
                 "signal_policy": {"mode": "adaptive", "active_profile": "normal", "data_fresh": False},
                 "traffic_observation": {"available": False, "source_id": "stale-camera"}, "image": "never-store-this"}
        a = ControllerTelemetry(1000, 3, archive_path=path)
        a.record(state, timestamp_ms=1000, monotonic_ms=1000)
        state["signal_policy"]["data_fresh"] = True
        a.record(state, timestamp_ms=2000, monotonic_ms=2000)
        assert a.query()["persistent"] is False
        assert a.query()["archive"]["retained_samples"] == 2
        b = ControllerTelemetry(500, 3, archive_path=path)
        assert b.query()["samples"] == []
        saved = b.query(session=a.session)
        assert saved["persistent"] and saved["interval_ms"] == 1000 and saved["retained_samples"] == 2
        assert [s["category"] for s in saved["samples"]] == ["fallback", "adaptive_fresh"]
        assert all(s["source_id"] is None and "image" not in s for s in saved["samples"])
        b.record(timestamp_ms=3000, monotonic_ms=10)
        state["traffic_observation"] = {"available": True, "source_id": "camera-b", "intersection_id": "junction-b",
                                        "provenance": "esp32_stream", "session_generation": 1, "source_epoch": 2,
                                        "mode_generation": 3, "source_timestamp_ms": 3490, "source_frame_number": 4}
        b.record(state, timestamp_ms=3500, monotonic_ms=510)
        assert b.query()["archive"]["retained_samples"] == 3
        saved = b.query(session=a.session)
        assert len(saved["samples"]) == 1 and saved["samples"][0]["timestamp_ms"] == 2000
        assert b.query(1)["samples"][0]["monotonic_ms"] == 510
        assert b.query(1, session=a.session)["samples"][0]["monotonic_ms"] == 2000
        assert b.query(session="missing")["samples"] == []
        assert b.query(session="missing")["interval_ms"] is None
        archive = ControllerTelemetryArchive(path, 3)
        _, exact, _, _ = archive.query(b.session)
        assert exact[-1]["source_frame_number"] == 4 and exact[-1]["source_timestamp_ms"] == 3490
        assert exact[-1]["strategy"] == "adaptive" and exact[-1]["profile"] == "normal"
        assert exact[0]["source_id"] is None and exact[0]["strategy"] is None
        archive.append("synthetic", 1000, {"timestamp_ms": 4000, "monotonic_ms": 0, "source_id": "x" * 300,
                       "image": "never-store-this", "profile": {"unexpected": "private"}})
        _, rows, _, _ = archive.query("synthetic")
        assert rows[0]["source_id"] is None and rows[0]["profile"] is None and "image" not in rows[0]
        with closing(sqlite3.connect(path)) as db:
            assert db.execute("SELECT COUNT(*) FROM controller_samples_v1").fetchone()[0] == 3
        broken = ControllerTelemetry(1000, 3, archive_path=Path(directory))
        broken.record(state, timestamp_ms=1000, monotonic_ms=0)
        result = broken.query()
        assert len(result["samples"]) == 1 and not result["archive"]["available"]
        assert result["archive"]["write_failures_current_session"] == 1 and result["archive"]["last_write_failed"]
        assert ControllerTelemetry(1000, 3).query()["archive"]["reason"] == "disabled"
    print("[PASS] bounded controller telemetry archive, restart/session isolation, retention, metadata privacy and storage-failure isolation")


if __name__ == "__main__":
    main()
