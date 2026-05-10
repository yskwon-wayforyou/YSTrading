from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class MarketDataset(Protocol):
    """Vendor-neutral offline dataset for OSS bridges (FinRL / Qlib)."""

    name: str

    def load_ohlcv(self): ...


class ParquetDataset:
    """Tier1 parquet reader (requires pandas installed)."""

    def __init__(self, path: str, *, name: str = "parquet") -> None:
        self.path = path
        self.name = name

    def load_ohlcv(self):
        import pandas as pd

        return pd.read_parquet(self.path)


class SqliteEventDataset:
    """Tier3 SQLite event-derived frame (minimal stub)."""

    def __init__(self, sqlite_path: str, *, name: str = "events") -> None:
        self.sqlite_path = sqlite_path
        self.name = name

    def load_ohlcv(self):
        import pandas as pd

        return pd.DataFrame([{"date": None, "open": 0, "high": 0, "low": 0, "close": 0, "volume": 0}])


def dataset_summary(ds: MarketDataset) -> dict[str, Any]:
    df = ds.load_ohlcv()
    return {"name": ds.name, "rows": len(df), "cols": list(df.columns)}
