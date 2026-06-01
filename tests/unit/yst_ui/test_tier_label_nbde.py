"""NBDE — yst_ui tier footer labels (no Qt required)."""

from __future__ import annotations

import pytest

from yst_ui.tier_footer import tier_label


@pytest.mark.unit
class TestTierLabelNormal:
    def test_tier_a(self) -> None:
        assert "실시간" in tier_label("A")


@pytest.mark.unit
class TestTierLabelBoundary:
    def test_unknown_tier(self) -> None:
        assert "확인" in tier_label("Z")


@pytest.mark.unit
class TestTierLabelAbnormal:
    def test_empty_maps_fallback(self) -> None:
        assert tier_label("")


@pytest.mark.unit
class TestTierLabelExceptional:
    def test_lower_case(self) -> None:
        assert tier_label("c") == tier_label("C")
