"""Bounded, metadata-only controller samples; independent of signal authority."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3


class ControllerTelemetryArchive:
    SESSION_LIST_LIMIT = 100

    def __init__(self, path: Path, capacity: int):
        if capacity < 1:
            raise ValueError("Telemetry archive capacity must be positive")
        self.path = Path(path)
        self.capacity = capacity

    def _connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path, timeout=0.25)
        try:
            connection.execute("""CREATE TABLE IF NOT EXISTS controller_samples_v1 (
                id INTEGER PRIMARY KEY, session TEXT NOT NULL, interval_ms INTEGER NOT NULL,
                timestamp_ms INTEGER NOT NULL, sample TEXT NOT NULL)""")
            connection.execute("CREATE INDEX IF NOT EXISTS controller_samples_v1_session ON controller_samples_v1(session, id)")
            connection.commit()
            return connection
        except Exception:
            connection.close()
            raise

    def append(self, session: str, interval_ms: int, sample: dict):
        # This is an explicit allowlist, not serialization of the live state, frame or detections.
        fields = ("timestamp_ms", "monotonic_ms", "category", "strategy", "profile", "phase",
                  "incident_hold", "fallback_reason", "observation_available", "source_id",
                  "intersection_id", "provenance", "session_generation", "source_epoch", "mode_generation",
                  "source_timestamp_ms", "source_frame_number")
        def scalar(value):
            return value[:256] if isinstance(value, str) else value if type(value) in (bool, int) else None
        row = {key: scalar(sample.get(key)) for key in fields}
        # Long identity values must not be truncated into a different valid identity.
        for key in ("source_id", "intersection_id", "provenance", "strategy", "profile"):
            if isinstance(sample.get(key), str) and len(sample[key]) > 256:
                row[key] = None
        with closing(self._connect()) as connection, connection:
            connection.execute("INSERT INTO controller_samples_v1(session, interval_ms, timestamp_ms, sample) VALUES (?, ?, ?, ?)",
                               (session, interval_ms, row["timestamp_ms"], json.dumps(row, separators=(",", ":"))))
            # Atomic insert + count retention. Never prune other traffic/capture data.
            connection.execute("""DELETE FROM controller_samples_v1 WHERE id <= (
                SELECT id FROM controller_samples_v1 ORDER BY id DESC LIMIT 1 OFFSET ?)""", (self.capacity,))

    def query(self, session: str | None = None, limit: int = 10000):
        with closing(self._connect()) as connection, connection:
            connection.execute("BEGIN")
            total, session_count = connection.execute("SELECT COUNT(*), COUNT(DISTINCT session) FROM controller_samples_v1").fetchone()
            sessions = [{"session": row[0], "interval_ms": row[1], "retained_samples": row[2],
                         "oldest_timestamp_ms": row[3], "newest_timestamp_ms": row[4]}
                        for row in connection.execute("""SELECT session, interval_ms, COUNT(*), MIN(timestamp_ms), MAX(timestamp_ms)
                            FROM controller_samples_v1 GROUP BY session, interval_ms ORDER BY MAX(id) DESC LIMIT ?""", (self.SESSION_LIST_LIMIT,))]
            status = {"available": True, "capacity": self.capacity, "retained_samples": total,
                      "retained_session_count": session_count, "sessions": sessions,
                      "session_list_limit": self.SESSION_LIST_LIMIT, "retention": "global_record_count"}
            if session is None:
                return status, [], None, 0
            count, interval = connection.execute("SELECT COUNT(*), MAX(interval_ms) FROM controller_samples_v1 WHERE session = ?", (session,)).fetchone()
            rows = connection.execute("SELECT sample FROM controller_samples_v1 WHERE session = ? ORDER BY id DESC LIMIT ?", (session, max(0, min(limit, self.capacity)))).fetchall()
            return status, [json.loads(row[0]) for row in reversed(rows)], interval, count
