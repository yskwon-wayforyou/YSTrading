from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from ml_pipeline.feature_eng import compute_features


def _artifact_root(explicit: Path | None) -> Path:
    env = os.environ.get("AST_ARTIFACT_DIR")
    if env:
        return Path(env)

    if explicit:
        return explicit
    from kis_core.user_paths import user_data_root

    return user_data_root() / "artifacts/demo"


class DemoSklearnInferenceAddon:
    """Loads sklearn pipeline from artifacts; propose_action returns buy/hold heuristic from p_up."""

    name = "demo_sklearn_inference"

    def __init__(self, root: Path | None = None) -> None:
        self._explicit_root = root
        self.root = _artifact_root(root)
        self._pipe = None

    async def on_startup(self, ctx: Any) -> None:
        import joblib

        _ = ctx
        self.root = _artifact_root(self._explicit_root)
        mp = self.root / "model.joblib"
        try:
            self._pipe = joblib.load(mp) if mp.exists() else None
        except Exception:
            self._pipe = None

    async def on_shutdown(self) -> None:
        self._pipe = None

    async def propose_action(self, ctx: Any, snapshot: dict[str, Any]) -> dict[str, Any] | None:
        _ = ctx
        if self._pipe is None:
            return {"status": "no_model", "detail": f"missing {self.root / 'model.joblib'}"}

        closes = snapshot.get("closes")
        if closes is None:
            pjson = snapshot.get("closes_json_path")
            if pjson and Path(pjson).exists():
                closes = json.loads(Path(pjson).read_text(encoding="utf-8"))
        if closes is None:
            sj = self.root / "seed_closes.json"
            if sj.exists():
                closes = json.loads(sj.read_text(encoding="utf-8"))
        if closes is None or len(closes) < 25:
            return {"status": "insufficient_history"}

        x, _ = compute_features(closes)
        if len(x) < 1:
            return {"status": "feature_failed"}
        row = x[-1:]
        proba = self._pipe.predict_proba(row)[0]
        pred = int(self._pipe.predict(row)[0])

        clf_classes = getattr(self._pipe, "classes_", None)
        if clf_classes is None:
            clf_classes = self._pipe.named_steps["rf"].classes_
        classes = clf_classes.tolist()

        p_up = float(proba[classes.index(1)]) if 1 in classes else float(proba[-1])
        signal = "buy" if pred == 1 and p_up >= 0.55 else "hold"
        return {
            "addon": self.name,
            "signal": signal,
            "predicted_class": pred,
            "p_up": round(p_up, 4),
            "artifact_dir": str(self.root),
        }
