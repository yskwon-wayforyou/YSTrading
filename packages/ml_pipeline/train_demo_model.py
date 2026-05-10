"""Train a small sklearn classifier on synthetic or provided close prices; write artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ml_pipeline.feature_eng import compute_features

DEFAULT_SUBDIR = ".auto_stock_trading/artifacts/demo"


def synthetic_closes(n: int = 420, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    walk = np.cumsum(rng.normal(0.0, 1.0, size=n)) + 100.0
    return np.maximum(walk, 1.0)


def train_demo(*, out_dir: Path, seed: int | None = 0) -> dict:
    """Fit model, persist model.joblib + seed_closes.json + meta.json."""

    out_dir.mkdir(parents=True, exist_ok=True)

    closes_path = out_dir / "seed_closes.json"
    meta_seed = int(seed) if seed is not None else 0

    walk = synthetic_closes(seed=meta_seed)
    closes_path.write_text(json.dumps(walk.tolist()), encoding="utf-8")

    x, y = compute_features(walk)
    if len(x) < 32:
        raise RuntimeError("too few rows after feature build")

    xt, xv, yt, yv = train_test_split(x, y, test_size=0.25, random_state=meta_seed)

    pipe = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "rf",
                RandomForestClassifier(
                    n_estimators=120,
                    max_depth=6,
                    random_state=meta_seed,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    pipe.fit(xt, yt)
    acc_v = float(accuracy_score(yv, pipe.predict(xv)))
    acc_t = float(accuracy_score(yt, pipe.predict(xt)))

    model_path = out_dir / "model.joblib"
    joblib.dump(pipe, model_path)

    meta = {
        "kind": "tabular_direction_v1",
        "train_rows": int(len(x)),
        "acc_train": acc_t,
        "acc_val": acc_v,
        "feature_names": ["ret_short", "ret_long", "vol_norm"],
        "random_state": meta_seed,
        "seed_closes_json": "seed_closes.json",
    }

    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # last window for UI smoke
    (out_dir / "summary.json").write_text(
        json.dumps({"last_close": float(walk[-1]), "acc_val": acc_v}, indent=2),
        encoding="utf-8",
    )

    return meta


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Train demo directional model")
    p.add_argument(
        "--output",
        type=Path,
        default=None,
        help=f"default: ~/{DEFAULT_SUBDIR}",
    )
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args(argv)
    out = args.output
    if out is None:
        out = Path.home() / Path(DEFAULT_SUBDIR)
    train_demo(out_dir=out, seed=args.seed)

    print(json.dumps({"ok": True, "out_dir": str(out.resolve())}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
