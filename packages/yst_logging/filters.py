"""Log filters — secret masking per OPS-003 §3.3."""

from __future__ import annotations

import logging
import re
from typing import ClassVar

_REDACTED = "[REDACTED]"


class SensitiveFilter(logging.Filter):
    """Mask secrets and partial account numbers before emit."""

    _KEY_PATTERNS: ClassVar[list[re.Pattern[str]]] = [
        re.compile(r"(?i)(appkey|appsecret|access_token|crtfc_key)\s*[=:]\s*\S+"),
        re.compile(r"(?i)Authorization:\s*\S+"),
    ]
    _ACCOUNT_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"\b(\d{8,12})\b")

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            msg = record.getMessage()
        except Exception:
            msg = str(record.msg)
        msg = self._mask_keys(msg)
        msg = self._mask_accounts(msg)
        record.msg = msg
        record.args = ()
        return True

    def _mask_keys(self, msg: str) -> str:
        out = msg

        def _sub(m: re.Match[str]) -> str:
            text = m.group(0)
            if text.lower().startswith("authorization"):
                return "Authorization: [REDACTED]"
            if "=" in text:
                key = text.split("=", 1)[0]
                return f"{key}={_REDACTED}"
            if ":" in text:
                key = text.split(":", 1)[0]
                return f"{key}: {_REDACTED}"
            return _REDACTED

        for pat in self._KEY_PATTERNS:
            out = pat.sub(_sub, out)
        return out

    def _mask_accounts(self, msg: str) -> str:
        def _acct(m: re.Match[str]) -> str:
            digits = m.group(1)
            return f"****{digits[-4:]}"

        return self._ACCOUNT_PATTERN.sub(_acct, msg)
