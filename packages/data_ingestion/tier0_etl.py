"""Tier0 daily bars ETL — P3-01 (offline CSV / synthetic; pykrx optional)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Bar1d:
    symbol: str
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


def default_bars_1d_dir(symbol: str, *, repo_root: Path | None = None) -> Path:
    root = repo_root or Path(__file__).resolve().parents[2]
    return root / "artifacts" / "datasets" / "bars_1d" / symbol


def bars_from_closes(symbol: str, closes: list[float], *, start_date: str = "2026-01-01") -> list[Bar1d]:
    """Synthetic daily bars when external API unavailable (tests / CI)."""
    out: list[Bar1d] = []
    for i, c in enumerate(closes):
        out.append(
            Bar1d(
                symbol=symbol,
                date=f"{start_date}+{i}",
                open=c,
                high=c * 1.01,
                low=c * 0.99,
                close=c,
                volume=1000.0,
            )
        )
    return out


def load_tier0_csv(path: Path) -> list[Bar1d]:
    import csv

    rows: list[Bar1d] = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(
                Bar1d(
                    symbol=row["symbol"],
                    date=row["date"],
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row.get("volume", 0)),
                )
            )
    return rows


def tier0_fetch(symbol: str, *, closes: list[float] | None = None) -> list[dict[str, Any]]:
    data = bars_from_closes(symbol, closes or [100.0, 101.0, 102.0, 101.5, 103.0])
    return [b.__dict__ for b in data]


def persist_bars_1d(bars: list[Bar1d], out_dir: Path, *, source: str = "SYN") -> Path:
    """Write Tier0 daily bars under DAT-003 path, preferring Parquet when available.

    This keeps `data_ingestion` free from hard dependencies (pandas/pyarrow are optional).
    """

    out_dir.mkdir(parents=True, exist_ok=True)
    part = out_dir / "part.parquet"
    try:
        import pandas as pd  # type: ignore

        df = pd.DataFrame([b.__dict__ for b in bars])
        df["source"] = source
        df.to_parquet(part)
        return part
    except Exception:
        # Fallback: CSV (tests/CI without ml extras)
        import csv

        csv_path = out_dir / "part.csv"
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(
                f,
                fieldnames=["date", "symbol", "open", "high", "low", "close", "volume", "source"],
            )
            w.writeheader()
            for b in bars:
                w.writerow({**b.__dict__, "source": source})
        return csv_path
