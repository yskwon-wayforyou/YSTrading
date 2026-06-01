"""NBDE tests for KIS circuit breaker — QS-016, RG-09."""

from __future__ import annotations

import time

import pytest

from kis_core.circuit_breaker import CircuitBreaker, CircuitOpenError, CircuitState


@pytest.mark.unit
class TestCircuitBreakerNormal:
    def test_starts_closed(self) -> None:
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout_sec=1.0)
        assert cb.state == CircuitState.CLOSED
        assert cb.allow_request() is True

    def test_success_resets_failure_count(self) -> None:
        cb = CircuitBreaker(failure_threshold=2)
        cb.record_failure()
        cb.record_success()
        cb.record_failure()
        assert cb.allow_request() is True


@pytest.mark.unit
class TestCircuitBreakerBoundary:
    def test_opens_after_threshold_failures(self) -> None:
        cb = CircuitBreaker(failure_threshold=2)
        cb.record_failure()
        assert cb.allow_request() is True
        cb.record_failure()
        assert cb.state == CircuitState.OPEN
        with pytest.raises(CircuitOpenError):
            cb.allow_request()


@pytest.mark.unit
class TestCircuitBreakerAbnormal:
    def test_open_rejects_until_half_open_probe(self) -> None:
        cb = CircuitBreaker(failure_threshold=1, recovery_timeout_sec=0.05)
        cb.record_failure()
        with pytest.raises(CircuitOpenError):
            cb.allow_request()
        time.sleep(0.06)
        assert cb.allow_request() is True
        assert cb.state == CircuitState.HALF_OPEN


@pytest.mark.unit
class TestCircuitBreakerExceptional:
    def test_half_open_failure_reopens(self) -> None:
        cb = CircuitBreaker(failure_threshold=1, recovery_timeout_sec=0.01)
        cb.record_failure()
        time.sleep(0.02)
        cb.allow_request()
        cb.record_failure()
        assert cb.state == CircuitState.OPEN
