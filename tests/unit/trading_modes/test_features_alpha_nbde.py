"""NBDE tests for shared alpha features — P3-07."""

from __future__ import annotations

import pytest

from trading_modes.shared.features_alpha import alpha_features, alpha_score


@pytest.mark.unit
class TestAlphaFeaturesNormal:
    def test_features_has_expected_keys(self) -> None:
        f = alpha_features([100, 101, 102])
        assert set(f.keys()) == {"ret_1", "vol"}

    def test_score_in_0_1(self) -> None:
        s = alpha_score([100, 101, 102, 103])
        assert 0.0 <= s <= 1.0


@pytest.mark.unit
class TestAlphaFeaturesBoundary:
    def test_len1_returns_zeros(self) -> None:
        f = alpha_features([100])
        assert f["ret_1"] == 0.0
        assert f["vol"] == 0.0


@pytest.mark.unit
class TestAlphaFeaturesAbnormal:
    def test_negative_prices_allowed(self) -> None:
        f = alpha_features([-100, -101])
        assert "ret_1" in f


@pytest.mark.unit
class TestAlphaFeaturesExceptional:
    def test_empty_iterable_returns_zeros(self) -> None:
        f = alpha_features([])
        assert f["ret_1"] == 0.0
        assert f["vol"] == 0.0

