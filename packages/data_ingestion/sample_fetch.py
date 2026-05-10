from __future__ import annotations

from pathlib import Path

_KR_COLUMNS = {"시가": "open", "고가": "high", "저가": "low", "종가": "close", "거래량": "volume"}


def fetch_sample_daily_to_parquet(
    symbol: str,
    outfile: Path,
    *,
    start: str = "20250102",
    end: str = "20250110",
) -> Path:
    """Persist daily OHLCV for `symbol` to Parquet. Uses pykrx when installed."""

    outfile.parent.mkdir(parents=True, exist_ok=True)
    try:
        from pykrx import stock
    except ImportError:
        import pandas as pd

        pd.DataFrame(
            [
                {"open": 1, "high": 2, "low": 1, "close": 2, "volume": 1000},
                {"open": 2, "high": 3, "low": 2, "close": 2, "volume": 800},
            ],
            index=pd.DatetimeIndex(pd.date_range("2025-01-02", periods=2, freq="B")),
        ).to_parquet(outfile)
        return outfile

    df = stock.get_market_ohlcv(start, end, symbol)
    df = df.rename(columns=_KR_COLUMNS)
    df.index.name = "date"
    outfile.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(outfile)
    return outfile
