"""NBDE tests for OPS-004 diagnostic pack script."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from scripts.collect_diagnostic_pack import _redact_yaml_text, collect


@pytest.mark.unit
class TestDiagPackNormal:
    def test_collect_creates_zip_with_manifest(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))
        out = tmp_path / "pack.zip"
        collect(out, correlation_id=None, profile="paper")
        assert out.is_file()
        with zipfile.ZipFile(out) as zf:
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert "generated_at" in manifest


@pytest.mark.unit
class TestDiagPackBoundary:
    def test_redact_preserves_keys(self) -> None:
        raw = "logging:\n  level: INFO\n"
        red = _redact_yaml_text(raw)
        assert "level:" in red
        assert "INFO" not in red


@pytest.mark.unit
class TestDiagPackAbnormal:
    def test_redact_ignores_comments(self) -> None:
        raw = "# comment\nx: 1\n"
        red = _redact_yaml_text(raw)
        assert "# comment" in red


@pytest.mark.unit
class TestDiagPackExceptional:
    def test_collect_without_user_data_still_ok(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HOME", str(tmp_path))
        out = tmp_path / "pack.zip"
        collect(out, correlation_id="deadbeef", profile=None)
        assert out.is_file()

