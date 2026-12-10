"""SQLite request log.

`sqlite3` is blocking, so every query runs in a worker thread via
`asyncio.to_thread`; the event loop keeps serving other requests meanwhile.
Each call opens its own short-lived connection, which keeps it thread-safe.
"""

import asyncio
import logging
import sqlite3
from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS request_logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id   TEXT    NOT NULL,
    created_at   TEXT    NOT NULL,          -- ISO-8601, UTC
    client       TEXT,                      -- client name, never the API key
    method       TEXT    NOT NULL,
    path         TEXT    NOT NULL,
    city         TEXT,
    status_code  INTEGER NOT NULL,
    duration_ms  REAL    NOT NULL,
    cached       INTEGER NOT NULL DEFAULT 0,
    unavailable  TEXT,                      -- comma-separated failed sources
    client_ip    TEXT
);
CREATE INDEX IF NOT EXISTS idx_logs_created_at ON request_logs (created_at);
CREATE INDEX IF NOT EXISTS idx_logs_city       ON request_logs (city);
"""

TRIP_PATH = "/v1/trip-info"


class RequestLog:
    def __init__(self, path: str):
        self.path = path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=5)
        conn.row_factory = sqlite3.Row
        return conn

    # --- setup ------------------------------------------------------------
    def _init(self) -> None:
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA journal_mode=WAL")  # readers do not block the writer
            conn.executescript(SCHEMA)
            conn.commit()

    async def init(self) -> None:
        await asyncio.to_thread(self._init)

    # --- writes -----------------------------------------------------------
    def _insert(self, entry: dict) -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                """INSERT INTO request_logs
                   (request_id, created_at, client, method, path, city, status_code,
                    duration_ms, cached, unavailable, client_ip)
                   VALUES (:request_id, :created_at, :client, :method, :path, :city, :status_code,
                           :duration_ms, :cached, :unavailable, :client_ip)""",
                entry,
            )
            conn.commit()

    async def record(self, **entry) -> None:
        entry.setdefault("created_at", datetime.now(UTC).isoformat(timespec="milliseconds"))
        entry["cached"] = int(bool(entry.get("cached")))
        try:
            await asyncio.to_thread(self._insert, entry)
        except sqlite3.Error:
            # Logging must never break the actual request.
            logger.exception("failed to write request log")

    # --- reads ------------------------------------------------------------
    def _stats(self) -> dict:
        since = (datetime.now(UTC) - timedelta(hours=24)).isoformat(timespec="milliseconds")
        with closing(self._connect()) as conn:
            total = conn.execute("SELECT COUNT(*) FROM request_logs").fetchone()[0]
            last_24h = conn.execute("SELECT COUNT(*) FROM request_logs WHERE created_at >= ?", (since,)).fetchone()[0]
            status_codes = {
                str(row["status_code"]): row["n"]
                for row in conn.execute(
                    "SELECT status_code, COUNT(*) AS n FROM request_logs GROUP BY status_code ORDER BY status_code"
                )
            }
            trip = conn.execute(
                """SELECT COUNT(*) AS n, COALESCE(SUM(cached), 0) AS cached, COALESCE(AVG(duration_ms), 0) AS avg_ms
                   FROM request_logs WHERE path = ? AND status_code = 200""",
                (TRIP_PATH,),
            ).fetchone()
            top_cities = [
                {"city": row["city"], "requests": row["n"]}
                for row in conn.execute(
                    """SELECT city, COUNT(*) AS n FROM request_logs
                       WHERE city IS NOT NULL AND status_code = 200
                       GROUP BY city ORDER BY n DESC, city LIMIT 5"""
                )
            ]
            failures: dict[str, int] = {}
            for row in conn.execute(
                "SELECT unavailable FROM request_logs WHERE unavailable IS NOT NULL AND unavailable != ''"
            ):
                for source in row["unavailable"].split(","):
                    failures[source] = failures.get(source, 0) + 1

        return {
            "total_requests": total,
            "requests_last_24h": last_24h,
            "status_codes": status_codes,
            "cache_hit_rate": round(trip["cached"] / trip["n"], 3) if trip["n"] else 0.0,
            "avg_duration_ms": round(trip["avg_ms"], 1),
            "top_cities": top_cities,
            "source_failures": failures,
        }

    async def stats(self) -> dict:
        return await asyncio.to_thread(self._stats)
