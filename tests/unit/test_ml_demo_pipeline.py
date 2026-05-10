import json
from pathlib import Path

import pytest

pytest.importorskip("sklearn")

from addons.host import AddonContext
from addons.inference_addon import DemoSklearnInferenceAddon
from ml_pipeline.train_demo_model import train_demo


def test_train_demo_writes_artifacts(tmp_path: Path) -> None:
    train_demo(out_dir=tmp_path, seed=1)
    assert (tmp_path / "model.joblib").exists()
    assert (tmp_path / "seed_closes.json").exists()
    meta = json.loads((tmp_path / "meta.json").read_text(encoding="utf-8"))
    assert meta["train_rows"] > 0


@pytest.mark.asyncio
async def test_demo_inference_addon_proposes(tmp_path: Path) -> None:
    train_demo(out_dir=tmp_path, seed=2)
    ad = DemoSklearnInferenceAddon(root=tmp_path)
    await ad.on_startup(object())
    ctx = AddonContext(profile_kind="paper", extra={})
    snap = {"closes_json_path": str(tmp_path / "seed_closes.json")}
    out = await ad.propose_action(ctx, snap)
    assert out is not None
    assert out.get("signal") in ("buy", "hold")
    assert "p_up" in out
    await ad.on_shutdown()
