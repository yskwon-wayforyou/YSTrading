from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class TradingEvent:
    ts_utc: str
    profile: str
    event_type: str
    payload: dict[str, Any]
    correlation_id: str


class EventStore:
    """Append-only SQLite backing Tier3 manual / API events."""

    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts_utc TEXT NOT NULL,
                    profile TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    correlation_id TEXT NOT NULL
                )
                """
            )
            c.commit()

    def append(
        self,
        *,
        profile: str,
        event_type: str,
        payload: dict[str, Any],
        correlation_id: str | None = None,
        ts_utc: str | None = None,
    ) -> int:
        ts = ts_utc or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        corr = correlation_id or str(uuid.uuid4())
        rowid = None
        with self._connect() as c:
            cur = c.execute(
                """INSERT INTO events (ts_utc, profile, event_type, payload_json, correlation_id)
                   VALUES (?, ?, ?, ?, ?)""",
                (ts, profile, event_type, json.dumps(payload, ensure_ascii=False), corr),
            )
            rowid = int(cur.lastrowid)
            c.commit()
        assert rowid is not None
        return rowid

    def chronologically(self, limit: int | None = None) -> list[TradingEvent]:
        """Ascending by id — for export / labeling."""

        sql = """SELECT ts_utc, profile, event_type, payload_json, correlation_id
                 FROM events ORDER BY id ASC"""
        params: tuple[Any, ...] = ()
        if limit is not None:
            sql += " LIMIT ?"
            params = (int(limit),)
        with self._connect() as c:
            rows = c.execute(sql, params).fetchall()
        return self._rows_to_events(rows)

    def recent(self, limit: int = 100) -> list[TradingEvent]:
        with self._connect() as c:
            rows = c.execute(
                """SELECT ts_utc, profile, event_type, payload_json, correlation_id
                    FROM events ORDER BY id DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return EventStore._rows_to_events(rows)

    def export_jsonl(self, path: Path, *, limit: int | None = None) -> int:
        """Write chronological events as JSON Lines (one object per row)."""

        events = self.chronologically(limit)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            for ev in events:
                row = {
                    "ts_utc": ev.ts_utc,
                    "profile": ev.profile,
                    "event_type": ev.event_type,
                    "payload": ev.payload,
                    "correlation_id": ev.correlation_id,
                }
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return len(events)

    @staticmethod
    def _rows_to_events(rows: list[Any]) -> list[TradingEvent]:
        out: list[TradingEvent] = []
        for ts, profile, etype, payload_s, corr in rows:
            out.append(
                TradingEvent(
                    ts_utc=str(ts),
                    profile=str(profile),
                    event_type=str(etype),
                    payload=json.loads(payload_s),
                    correlation_id=str(corr),
                )
            )
        return out
