"""모의/실전 로그인 정보 분리 편집 및 시작 투자 구분 설정."""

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

from gui_desktop.gui_settings import load_gui_settings, persist_account_fields, save_startup_profile_kind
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
        self.setWindowTitle("설정 — 계좌·로그인 정보")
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

        g0 = QGroupBox("앱 시작 시 사용할 투자 구분 (재시작 후에도 유지)")
        h0 = QHBoxLayout(g0)
        self._rb_paper = QRadioButton("모의투자")
        self._rb_live = QRadioButton("실전투자")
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

        gs_acc = load_gui_settings()
        g_acc = QGroupBox("내 계좌 (잔고·주문에 사용)")
        f_acc = QFormLayout(g_acc)
        self._cano = QLineEdit(gs_acc.account_cano)
        self._cano.setPlaceholderText("8자리 숫자 예: 12345678")
        self._prdt = QLineEdit(gs_acc.account_acnt_prdt_cd or "01")
        self._prdt.setPlaceholderText("2자리 예: 01")
        f_acc.addRow(QLabel("계좌번호(8자리)"), self._cano)
        f_acc.addRow(QLabel("상품코드"), self._prdt)
        root.addWidget(g_acc)

        tabs = QTabWidget()
        paper_seed = _kind_block(vd, ProfileKind.PAPER.value, DEFAULT_KIS_PAPER_BASE_URL_STR)
        self._paper_url = QLineEdit(paper_seed["base_url"])
        self._paper_key = QLineEdit(paper_seed["app_key"])
        self._paper_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._paper_sec = QLineEdit(paper_seed["app_secret"])
        self._paper_sec.setEchoMode(QLineEdit.EchoMode.Password)

        w_p = QWidget()
        f_p = QFormLayout(w_p)
        f_p.addRow(QLabel("서버 주소(URL)"), self._paper_url)
        f_p.addRow(QLabel("앱 키 (모의)"), self._paper_key)
        f_p.addRow(QLabel("앱 시크릿(App Secret, 계좌 비밀번호 아님)"), self._paper_sec)
        tabs.addTab(w_p, "모의투자")

        lk = _kind_block(vd, ProfileKind.LIVE.value, DEFAULT_KIS_LIVE_BASE_URL_STR)
        self._live_url = QLineEdit(lk["base_url"])
        self._live_key = QLineEdit(lk["app_key"])
        self._live_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._live_sec = QLineEdit(lk["app_secret"])
        self._live_sec.setEchoMode(QLineEdit.EchoMode.Password)

        w_l = QWidget()
        f_l = QFormLayout(w_l)
        f_l.addRow(QLabel("서버 주소(URL)"), self._live_url)
        f_l.addRow(QLabel("앱 키 (실전)"), self._live_key)
        f_l.addRow(QLabel("앱 시크릿(App Secret, 계좌 비밀번호 아님)"), self._live_sec)
        tabs.addTab(w_l, "실전투자")

        root.addWidget(tabs)

        g_dart = QGroupBox("DART (공시) — API 키(암호 저장)")
        f_dart = QFormLayout(g_dart)
        dart_seed = ""
        if isinstance(vd.get("dart"), dict) and isinstance(vd["dart"].get("api_key"), str):
            dart_seed = str(vd["dart"]["api_key"])
        elif isinstance(vd.get("dart_api_key"), str):
            dart_seed = str(vd.get("dart_api_key") or "")
        self._dart_key = QLineEdit(dart_seed)
        self._dart_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._dart_key.setPlaceholderText("OpenDART API 키 (crtfc_key)")
        f_dart.addRow(QLabel("DART API 키"), self._dart_key)
        root.addWidget(g_dart)

        hint = QLabel(
            "「확인」을 누르면 계좌번호·상품코드·시작할 모드(모의/실전)는 항상 저장됩니다.\n"
            "모의·실전 앱 키·앱 시크릿을 모두 입력하고, PC에 암호 보안키가 설정된 경우에만 "
            "로그인 정보가 암호 파일로 함께 저장됩니다."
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
        cano = self._cano.text().strip()
        prdt = self._prdt.text().strip() or "01"
        persist_account_fields(cano=cano, acnt_prdt_cd=prdt)

        self._result_startup = ProfileKind.LIVE.value if self._rb_live.isChecked() else ProfileKind.PAPER.value
        save_startup_profile_kind(self._result_startup)

        pk = self._paper_key.text().strip()
        ps = self._paper_sec.text().strip()
        lk = self._live_key.text().strip()
        ls = self._live_sec.text().strip()
        dart_key = self._dart_key.text().strip()
        partial = bool(pk or ps or lk or ls)
        all_creds = bool(pk and ps and lk and ls)
        vault_key_ok = bool(os.environ.get("AST_KIS_VAULT_KEY", "").strip())

        if (all_creds or dart_key) and vault_key_ok:
            pu = self._paper_url.text().strip() or DEFAULT_KIS_PAPER_BASE_URL_STR
            lu = self._live_url.text().strip() or DEFAULT_KIS_LIVE_BASE_URL_STR
            paper_block = {"app_key": pk, "app_secret": ps, "base_url": pu}
            live_block = {"app_key": lk, "app_secret": ls, "base_url": lu}
            merged: dict[str, Any] = {
                "schema": 1,
                ProfileKind.PAPER.value: dict(paper_block) if all_creds else {},
                ProfileKind.LIVE.value: dict(live_block) if all_creds else {},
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
                if all_creds:
                    merged[ProfileKind.PAPER.value] = dict(paper_block)
                    merged[ProfileKind.LIVE.value] = dict(live_block)
                if dart_key:
                    merged.setdefault("dart", {})
                    if isinstance(merged.get("dart"), dict):
                        merged["dart"]["api_key"] = dart_key
                write_kis_vault(merged, user_kis_vault_path())
            except KisVaultError as e:
                QMessageBox.critical(self, "저장 오류", str(e))
                return
            QMessageBox.information(self, "저장", "계좌·모드와 암호 저장 파일을 갱신했습니다.")
        elif (all_creds or dart_key) and not vault_key_ok:
            QMessageBox.warning(
                self,
                "저장 안내",
                "암호 보안키가 없어 DART/로그인 정보는 암호 파일에 저장하지 않았습니다.\n"
                "계좌와 시작 모드만 저장했습니다.",
            )
        elif partial and not all_creds:
            QMessageBox.warning(
                self,
                "저장 안내",
                "키 입력이 덜 되어 암호 파일에는 저장하지 않았습니다.\n계좌·시작 모드만 저장했습니다.",
            )
        else:
            QMessageBox.information(self, "저장", "계좌·시작 투자 구분을 저장했습니다.")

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
