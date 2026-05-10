from __future__ import annotations

from kis_core.config import DEFAULT_KIS_LIVE_BASE_URL_STR, DEFAULT_KIS_PAPER_BASE_URL_STR


def fill_paper_profile_fields(mw) -> None:
    mw.profile.setCurrentText("paper")
    mw.paper_base_url.setText(DEFAULT_KIS_PAPER_BASE_URL_STR)
    mw.paper_app_key.setText("GUI_TEST_PAPER_KEY")
    mw.paper_app_secret.setText("GUI_TEST_PAPER_SECRET")
    mw.live_base_url.setText(DEFAULT_KIS_LIVE_BASE_URL_STR)
    mw.live_app_key.setText("_LIVE_DUMMY_")
    mw.live_app_secret.setText("_LIVE_DUMMY_SECRET_")


def fill_live_profile_fields(mw) -> None:
    mw.profile.setCurrentText("live")
    mw.live_base_url.setText(DEFAULT_KIS_LIVE_BASE_URL_STR)
    mw.live_app_key.setText("GUI_TEST_LIVE_KEY")
    mw.live_app_secret.setText("GUI_TEST_LIVE_SECRET")
    mw.paper_base_url.setText(DEFAULT_KIS_PAPER_BASE_URL_STR)
    mw.paper_app_key.setText("_PAPER_DUMMY_")
    mw.paper_app_secret.setText("_PAPER_DUMMY_SECRET_")
