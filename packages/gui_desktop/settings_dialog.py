"""모의/실전 자격증명 분리 편집 및 시작 프로필 설정."""

from __future__ import annotations

import os
from typing import Any

from PySide6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QRadioButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from kis_core.config import (
    DEFAULT_KIS_LIVE_BASE_URL_STR,
    DEFAULT_KIS_PAPER_BASE_URL_STR,
    ProfileKind,
)
from kis_core.kis_vault import (
    KisVaultError,
    deep_merge_vault,
    load_kis_vault,
    resolve_vault_path,
    user_kis_vault_path,
    write_kis_vault,
)


def _kind_block(vault: dict[str, Any], kind: str, default_url: str) -> dict[str, str]:
    b = vault.get(kind)
    out = {"app_key": "", "app_secret": "", "base_url": default_url}
    if isinstance(b, dict):
        if isinstance(b.get("app_key"), str):
            out["app_key"] = b["app_key"]
        if isinstance(b.get("app_secret"), str):
            out["app_secret"] = b["app_secret"]
        if isinstance(b.get("base_url"), str) and b["base_url"].strip():
            out["base_url"] = b["base_url"].strip()
    return out


class SettingsDialog(QDialog):
    def __init__(
        self,
        parent: QWidget | None,
        *,
        startup_profile_kind: str,
        seed_vault_doc: dict[str, Any] | None = None,
        seed_from_main: dict[str, dict[str, str]] | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("설정 — 모의/실전 및 자격증명")
        self._result_startup: str = ProfileKind.PAPER.value

        vd: dict[str, Any] = dict(seed_vault_doc or {})
        vd.setdefault("schema", 1)

        if seed_from_main:
            for pk, creds in seed_from_main.items():
                if not isinstance(creds, dict):
                    continue
                vd.setdefault(pk, {})
                blk = vd[pk]
                if not isinstance(blk, dict):
                    vd[pk] = {}
                    blk = vd[pk]
                if creds.get("app_key"):
                    blk["app_key"] = creds["app_key"]
                if creds.get("app_secret"):
                    blk["app_secret"] = creds["app_secret"]
                if creds.get("base_url"):
                    blk["base_url"] = creds["base_url"]

        root = QVBoxLayout(self)

        g0 = QGroupBox("앱 시작 시 활성 프로필 (재시작 후에도 유지)")
        h0 = QHBoxLayout(g0)
        self._rb_paper = QRadioButton("모의투자 (paper)")
        self._rb_live = QRadioButton("실전투자 (live)")
        bg = QButtonGroup(self)
        bg.addButton(self._rb_paper)
        bg.addButton(self._rb_live)
        if startup_profile_kind == ProfileKind.LIVE.value:
            self._rb_live.setChecked(True)
        else:
            self._rb_paper.setChecked(True)
        h0.addWidget(self._rb_paper)
        h0.addWidget(self._rb_live)
        root.addWidget(g0)

        tabs = QTabWidget()
        paper_seed = _kind_block(vd, ProfileKind.PAPER.value, DEFAULT_KIS_PAPER_BASE_URL_STR)
        self._paper_url = QLineEdit(paper_seed["base_url"])
        self._paper_key = QLineEdit(paper_seed["app_key"])
        self._paper_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._paper_sec = QLineEdit(paper_seed["app_secret"])
        self._paper_sec.setEchoMode(QLineEdit.EchoMode.Password)

        w_p = QWidget()
        f_p = QFormLayout(w_p)
        f_p.addRow(QLabel("REST 베이스 URL"), self._paper_url)
        f_p.addRow(QLabel("App Key (모의)"), self._paper_key)
        f_p.addRow(QLabel("App Secret (모의)"), self._paper_sec)
        tabs.addTab(w_p, "모의투자")

        lk = _kind_block(vd, ProfileKind.LIVE.value, DEFAULT_KIS_LIVE_BASE_URL_STR)
        self._live_url = QLineEdit(lk["base_url"])
        self._live_key = QLineEdit(lk["app_key"])
        self._live_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._live_sec = QLineEdit(lk["app_secret"])
        self._live_sec.setEchoMode(QLineEdit.EchoMode.Password)

        w_l = QWidget()
        f_l = QFormLayout(w_l)
        f_l.addRow(QLabel("REST 베이스 URL"), self._live_url)
        f_l.addRow(QLabel("App Key (실전)"), self._live_key)
        f_l.addRow(QLabel("App Secret (실전)"), self._live_sec)
        tabs.addTab(w_l, "실전투자")

        root.addWidget(tabs)

        hint = QLabel(
            "확인 시 모의·실전 키가 서로 분리된 상태로 암호화 볼트에 함께 저장됩니다 "
            "(환경변수 AST_KIS_VAULT_KEY 필요).\n"
            "기본 저장 위치: ~/.auto_stock_trading/kis_vault.enc"
        )
        hint.setWordWrap(True)
        root.addWidget(hint)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(self._on_accept)
        box.rejected.connect(self.reject)
        root.addWidget(box)

    def startup_profile_kind(self) -> str:
        return self._result_startup

    def _on_accept(self) -> None:
        pk = self._paper_key.text().strip()
        ps = self._paper_sec.text().strip()
        lk = self._live_key.text().strip()
        ls = self._live_sec.text().strip()

        if not pk or not ps or not lk or not ls:
            QMessageBox.warning(
                self,
                "입력",
                "모의·실전 각각 App Key / App Secret 전부 입력해야 합니다.",
            )
            return

        pu = self._paper_url.text().strip() or DEFAULT_KIS_PAPER_BASE_URL_STR
        lu = self._live_url.text().strip() or DEFAULT_KIS_LIVE_BASE_URL_STR

        if not os.environ.get("AST_KIS_VAULT_KEY"):
            QMessageBox.critical(
                self,
                "암호화 키 없음",
                "볼트 저장을 위해 환경변수 AST_KIS_VAULT_KEY 가 필요합니다.",
            )
            return

        paper_block = {"app_key": pk, "app_secret": ps, "base_url": pu}
        live_block = {"app_key": lk, "app_secret": ls, "base_url": lu}
        merged: dict[str, Any] = {
            "schema": 1,
            ProfileKind.PAPER.value: dict(paper_block),
            ProfileKind.LIVE.value: dict(live_block),
        }

        try:
            uvp = user_kis_vault_path()
            rv = resolve_vault_path()
            source = uvp if uvp.is_file() else rv
            if source is not None and source.is_file():
                old = load_kis_vault(source)
                if isinstance(old, dict):
                    deep_merge_vault(old, merged)
                    merged = old
                    merged.setdefault("schema", 1)
            merged[ProfileKind.PAPER.value] = paper_block
            merged[ProfileKind.LIVE.value] = live_block
            write_kis_vault(merged, user_kis_vault_path())
        except KisVaultError as e:
            QMessageBox.critical(self, "볼트", str(e))
            return

        self._result_startup = ProfileKind.LIVE.value if self._rb_live.isChecked() else ProfileKind.PAPER.value
        QMessageBox.information(self, "저장", "설정 및 암호화 볼트를 저장했습니다.")
        self.accept()


def dialog_seed_vault_dict() -> dict[str, Any]:
    """Decrypt existing vault when path + ``AST_KIS_VAULT_KEY`` exist (어떤 후보라도)."""

    if not os.environ.get("AST_KIS_VAULT_KEY"):
        return {}
    vp = resolve_vault_path()
    if vp is None:
        return {}
    try:
        d = load_kis_vault(vp)
        return d if isinstance(d, dict) else {}
    except KisVaultError:
        return {}
