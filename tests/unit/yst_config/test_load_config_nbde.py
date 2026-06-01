"""NBDE tests for config loader — OPS-003 §8."""

from __future__ import annotations

from pathlib import Path

import pytest

from yst_config import load_config


@pytest.mark.unit
class TestLoadConfigNormal:
    def test_loads_repo_defaults(self) -> None:
        cfg = load_config()
        assert cfg["logging"]["level"] == "INFO"
        assert cfg["logging"]["json_lines"] is True
        assert cfg["logging"]["mask_secrets"] is True


@pytest.mark.unit
class TestLoadConfigBoundary:
    def test_expands_tilde_in_log_dir(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        custom = tmp_path / "custom.yaml"
        custom.write_text(
            "logging:\n  dir: '~/yst_logs'\n  level: DEBUG\n",
            encoding="utf-8",
        )
        cfg = load_config(path=custom)
        assert str(cfg["logging"]["dir"]).startswith(str(Path.home()))


@pytest.mark.unit
class TestLoadConfigAbnormal:
    def test_missing_file_raises(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_config(path=tmp_path / "nope.yaml")


@pytest.mark.unit
class TestLoadConfigExceptional:
    def test_invalid_yaml_raises(self, tmp_path: Path) -> None:
        bad = tmp_path / "bad.yaml"
        bad.write_text("logging: [", encoding="utf-8")
        import yaml

        with pytest.raises(yaml.YAMLError):
            load_config(path=bad)
