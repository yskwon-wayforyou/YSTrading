"""Create minimal parquet and summarize via MarketDataset."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pandas as pd

from ml_pipeline.dataset import ParquetDataset, dataset_summary


def run() -> int:
    with tempfile.TemporaryDirectory() as d:

        pq = Path(d) / "s.parquet"
        pd.DataFrame(
            [{"open": 1, "high": 2, "low": 1, "close": 2, "volume": 100}],
            index=pd.DatetimeIndex(pd.to_datetime(["2025-01-02"])),
        ).to_parquet(pq)
        summary = dataset_summary(ParquetDataset(str(pq)))
        print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
