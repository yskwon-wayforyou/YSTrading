#!/usr/bin/env python3
"""Offline stub: summarizes a MarketDataset — swap body for FinRL/Qlib orchestration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ml_pipeline.dataset import ParquetDataset, dataset_summary


def main() -> None:
    p = argparse.ArgumentParser(description="Baseline train stub")
    p.add_argument("--parquet", type=Path, required=True)
    args = p.parse_args()
    ds = ParquetDataset(str(args.parquet))
    print(json.dumps(dataset_summary(ds), indent=2, default=str))


if __name__ == "__main__":
    main()
