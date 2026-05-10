import kis_core.ws_optional as w


def test_ws_status_contains_off(monkeypatch) -> None:
    monkeypatch.delenv("AST_KIS_WS", raising=False)
    assert "off" in w.ws_status_hint().lower()


def test_ws_status_reflects_env(monkeypatch) -> None:
    monkeypatch.setenv("AST_KIS_WS", "1")
    assert "on" in w.ws_status_hint().lower()


def test_websocket_env_enabled_none_false(monkeypatch) -> None:
    monkeypatch.delenv("AST_KIS_WS", raising=False)
    assert not w.websocket_env_enabled()
