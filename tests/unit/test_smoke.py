"""M0 smoke — package import and pytest wiring."""

from __future__ import annotations

import pytest


@pytest.mark.unit
class TestSmokeNormal:
    def test_import_yst_logging(self) -> None:
        import yst_logging  # noqa: F401

    def test_import_yst_config(self) -> None:
        import yst_config  # noqa: F401


@pytest.mark.unit
class TestSmokeBoundary:
    def test_python_version_at_least_39(self) -> None:
        import sys

        assert sys.version_info >= (3, 9)


@pytest.mark.unit
class TestSmokeAbnormal:
    def test_unknown_package_raises(self) -> None:
        with pytest.raises(ModuleNotFoundError):
            __import__("yst_nonexistent_xyz")


@pytest.mark.unit
class TestSmokeExceptional:
    def test_pytest_markers_registered(self, pytestconfig: pytest.Config) -> None:
        markers = {m.split(":")[0] for m in pytestconfig.getini("markers")}
        assert "unit" in markers
        assert "scenario" in markers
