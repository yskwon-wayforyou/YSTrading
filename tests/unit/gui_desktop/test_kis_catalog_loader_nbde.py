from __future__ import annotations

import json
from pathlib import Path

import pytest

pytestmark = [pytest.mark.unit]


def test_load_catalog_entries_from_repo_json(tmp_path: Path, monkeypatch) -> None:
    from gui_desktop import kis_catalog_loader as mod

    sample = {
        "categories": {
            "auth": {
                "apis": [
                    {
                        "api_id": "auth_token",
                        "status": "implemented",
                        "screen": "자동",
                        "method": "POST",
                        "path": "/oauth2/tokenP",
                        "title_ko": "토큰",
                        "official_url": "https://example.com",
                    }
                ]
            }
        }
    }
    p = tmp_path / "kis_openapi_catalog.json"
    p.write_text(json.dumps(sample), encoding="utf-8")
    monkeypatch.setattr(mod, "catalog_json_path", lambda: p)

    rows = mod.load_catalog_entries()
    assert len(rows) == 1
    assert rows[0].api_id == "auth_token"
    assert rows[0].status == "implemented"
