"""Personal RNN training smoke — P4-03 (logistic regression stand-in for CI)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def train_rnn_personal(closes: list[float], out_dir: Path, *, epochs: int = 1) -> dict:
    from sklearn.linear_model import LogisticRegression

    from ml_pipeline.sequences import build_sequences

    out_dir.mkdir(parents=True, exist_ok=True)
    x, y = build_sequences(closes)
    if len(x) < 2:
        raise ValueError("need more sequence rows")
    clf = LogisticRegression(max_iter=200)
    for _ in range(max(1, epochs)):
        clf.fit(x, y)
    import joblib

    model_path = out_dir / "rnn_personal.joblib"
    joblib.dump(clf, model_path)
    meta = {"rows": len(x), "epochs": epochs, "model": str(model_path)}
    (out_dir / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return meta


def main() -> None:
    p = argparse.ArgumentParser(description="Train personal RNN smoke model")
    p.add_argument("--closes-json", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--epochs", type=int, default=1)
    args = p.parse_args()
    closes = json.loads(args.closes_json.read_text(encoding="utf-8"))
    train_rnn_personal(closes, args.out, epochs=args.epochs)


if __name__ == "__main__":
    main()
