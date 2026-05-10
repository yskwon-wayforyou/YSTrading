import json
from pathlib import Path

from event_store.sqlite_store import EventStore


def test_event_store_roundtrip(tmp_path: Path) -> None:
    p = tmp_path / "e.sqlite"
    db = EventStore(p)
    row = db.append(profile="paper", event_type="x", payload={"a": 1})
    assert row > 0
    items = db.recent(10)
    assert len(items) == 1
    assert items[0].payload["a"] == 1


def test_recent_newest_first(tmp_path: Path) -> None:
    db = EventStore(tmp_path / "e2.sqlite")
    db.append(profile="paper", event_type="a", payload={"i": 1})
    db.append(profile="paper", event_type="b", payload={"i": 2})
    r = db.recent(10)
    assert [x.payload["i"] for x in r] == [2, 1]


def test_chronologically_and_export_jsonl(tmp_path: Path) -> None:
    db = EventStore(tmp_path / "e3.sqlite")
    db.append(profile="paper", event_type="a", payload={"i": 1})
    db.append(profile="paper", event_type="b", payload={"i": 2})
    asc = db.chronologically()
    assert [x.payload["i"] for x in asc] == [1, 2]
    out = tmp_path / "ev.jsonl"
    n = db.export_jsonl(out)
    assert n == 2
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    first = json.loads(lines[0])
    assert first["payload"]["i"] == 1
