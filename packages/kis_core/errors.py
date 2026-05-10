from __future__ import annotations


class KisError(Exception):
    """Base for kis_core."""


class ProfileMismatchError(KisError):
    """paper/live host or configuration inconsistency."""


class KisApiError(KisError):
    """HTTP or KIS JSON error body."""

    def __init__(self, message: str, *, status_code: int | None = None, rt_cd: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.rt_cd = rt_cd


class TokenError(KisError):
    """OAuth token issuance failed."""


class ValidationError(KisError):
    """Order or input validation (no API call)."""
