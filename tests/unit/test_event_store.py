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
