"""pytest fixtures for scenario tests with HTML reports."""

from __future__ import annotations

import pytest

from tests.gui.conftest import (
    _gui_test_force_classic_tabs,
    _gui_tests_show_cred_panel,
    isolated_home,
    main_window,
    main_window_tabs,
    noop_message_boxes,
    unblock_run_blocking,
)
from tests.scenario.support.session import ScenarioSession


@pytest.fixture(autouse=True)
def _scenario_gui_env(_gui_tests_show_cred_panel, _gui_test_force_classic_tabs) -> None:
    """Reuse GUI headless defaults from tests.gui.conftest autouse hooks."""


@pytest.fixture(autouse=True)
def _scenario_unblock_run_blocking(unblock_run_blocking) -> None:
    """respx + Qt: avoid asyncio.run deadlock in scenario order/quote paths."""


@pytest.fixture
def scenario_session(request: pytest.FixtureRequest) -> ScenarioSession:
    session = ScenarioSession()
    yield session
    if session.run_dir is not None and session.run_dir.name.endswith("_running"):
        rep = getattr(request.node, "rep_call", None)
        passed = rep is not None and rep.passed
        index = session.finish(passed=passed)
        print(f"\n[scenario-report] file://{index}")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
