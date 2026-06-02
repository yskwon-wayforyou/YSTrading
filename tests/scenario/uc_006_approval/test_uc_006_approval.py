"""UC-006 — AI trade approval queue GUI."""

from __future__ import annotations

import pytest
from PySide6.QtCore import Qt

from gui.test_helpers import recent_event_types

pytestmark = [pytest.mark.scenario]


def _approval_widget(main_window):
    panel = getattr(main_window, "ml_model_panel", None)
    assert panel is not None
    widget = getattr(panel, "_approval_queue", None)
    assert widget is not None
    return widget


@pytest.mark.normal
def test_uc_006_normal_approve_flow(
    main_window_tabs,
    qtbot,
    scenario_session,
    noop_message_boxes,
) -> None:
    scenario_session.begin(uc="UC-006", scr="SCR-ML", nbde="N", test_nodeid="uc006_normal")
    win = main_window_tabs
    win._focus_tab(win.ml_model_panel)
    qtbot.wait(200)
    approval = _approval_widget(win)

    def step_proposal() -> None:
        assert win.quick.request_demo_ai_proposal()

    scenario_session.step(
        title="1. AI 제안 생성",
        expectation="approval_pending",
        capture_widget=win,
        action=step_proposal,
    )

    approval.refresh()
    assert approval._table.rowCount() >= 1
    approval._table.selectRow(0)
    qtbot.mouseClick(approval._btn_approve, Qt.MouseButton.LeftButton)
    qtbot.wait(300)

    def step_approve() -> None:
        assert "approval_approved" in recent_event_types(win)

    scenario_session.step(
        title="2. 승인 처리",
        expectation="approval_approved 감사",
        capture_widget=win,
        action=step_approve,
    )


@pytest.mark.boundary
def test_uc_006_boundary_list_refresh(main_window_tabs, qtbot, noop_message_boxes) -> None:
    win = main_window_tabs
    win._focus_tab(win.ml_model_panel)
    approval = _approval_widget(win)
    win.quick.request_demo_ai_proposal()
    approval.refresh()
    assert approval._table.rowCount() == 1


def test_uc_006_abnormal_approve_without_selection(main_window_tabs, qtbot, noop_message_boxes) -> None:
    win = main_window_tabs
    win._focus_tab(win.ml_model_panel)
    approval = _approval_widget(win)
    before_approved = recent_event_types(win, last=20).count("approval_approved")
    approval._table.setRowCount(0)
    qtbot.mouseClick(approval._btn_approve, Qt.MouseButton.LeftButton)
    qtbot.wait(200)
    after_approved = recent_event_types(win, last=20).count("approval_approved")
    assert after_approved == before_approved


@pytest.mark.exceptional
def test_uc_006_exceptional_reject_flow(main_window_tabs, qtbot, noop_message_boxes) -> None:
    win = main_window_tabs
    win._focus_tab(win.ml_model_panel)
    approval = _approval_widget(win)
    win.quick.request_demo_ai_proposal()
    approval.refresh()
    approval._table.selectRow(0)
    qtbot.mouseClick(approval._btn_reject, Qt.MouseButton.LeftButton)
    qtbot.wait(300)
    assert "approval_rejected" in recent_event_types(win)
