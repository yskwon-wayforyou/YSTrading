from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import gui_desktop.async_util as _async_gui
from addons.host import AddonContext, AddonHost
from event_store.sqlite_store import EventStore
from gui_desktop.account_selector import (
    collect_account_refs,
    populate_account_combo,
    sync_hidden_account_fields,
)
from gui_desktop.gui_settings import (
    load_gui_settings,
    persist_account_fields,
    save_startup_profile_kind,
)
from kis_core.client import KisHttpClient
from kis_core.config import (
    DEFAULT_KIS_LIVE_BASE_URL_STR,
    DEFAULT_KIS_PAPER_BASE_URL_STR,
    KisProfile,
    ProfileKind,
)
from kis_core.domestic.balance import inquire_integrated_balance
from kis_core.errors import ProfileMismatchError
from kis_core.errors import ValidationError as KISValidationError
from kis_core.kis_vault import (
    KisVaultError,
    deep_merge_vault,
    load_kis_vault,
    user_kis_vault_path,
    write_kis_vault,
)
from kis_core.risk_guard import RiskGuard
from kis_core.services.order import OrderSide, StockOrderIntent
from trading_modes.adapters.kis_order import make_kis_order_submit
from trading_modes.adapters.kis_quote import KisQuotePort
from trading_modes.approval_gate import ApprovalGate
from trading_modes.domain.dtos import ActionProposalDTO, ModeActionDTO, OrderFormDTO
from trading_modes.domain.mode import TradingMode
from trading_modes.orchestrator import ModeOrchestrator
from yst_ui.tier_footer import TierFooter
from yst_ui.viewmodels.order_vm import OrderViewModel


def _default_data_dir() -> Path:
    from kis_core.user_paths import user_data_root

    return user_data_root()


@dataclass
class UiPrefs:
    data_dir: Path = field(default_factory=_default_data_dir)


class TradingQuickPanel(QWidget):
    """데스크톱 내 빠른 매매(MVP)·감사로그 패널. 메뉴바는 MainShell 에 둔다."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._prefs = UiPrefs()
        self._prefs.data_dir.mkdir(parents=True, exist_ok=True)
        self._gui_settings = load_gui_settings()
        self._store = EventStore(self._prefs.data_dir / "events.sqlite3")
        self._addon_host = AddonHost()
        self._risk_guard = RiskGuard()
        self._quote_port: KisQuotePort | None = None
        self._tier_footer: TierFooter | None = None
        self._approval_gate = ApprovalGate(_audit=lambda et, pl: self._audit(et, pl))

        def _demo_inference(_payload: dict) -> ActionProposalDTO:
            return ActionProposalDTO(
                side="BUY",
                confidence=0.75,
                model_version="demo-v1",
                rationale={"note": "practice proposal"},
            )

        submit_fn = make_kis_order_submit(
            run_blocking=_async_gui.run_blocking,
            build_profile=self._build_profile_model,
            get_account=lambda: (
                self.cano.text().strip(),
                self.acnt_prdt.text().strip() or "01",
            ),
            risk_guard=self._risk_guard,
            quote_age_sec=self._quote_age_sec,
            audit=self._audit,
            live_confirm=self._live_order_confirm,
        )
        self._orchestrator = ModeOrchestrator(
            approval_gate=self._approval_gate,
            submit_order=submit_fn,
            run_inference=_demo_inference,
        )
        self._order_vm = OrderViewModel(orchestrator=self._orchestrator)

        layout = QVBoxLayout(self)

        default_art = _default_data_dir() / "artifacts/demo"
        self.artifact_dir = QLineEdit(str(default_art))
        self.btn_art_apply = QPushButton("폴더 반영 후 예측·연동 다시 불러오기")
        self.btn_art_apply.clicked.connect(self.on_reload_addons_env)
        self.btn_train_demo = QPushButton("예시 모델 만들기 (연습용)")
        self.btn_train_demo.clicked.connect(self.on_train_demo_model)
        self.btn_model_hint = QPushButton("모델 참고안 보기")
        self.btn_model_hint.clicked.connect(self.on_model_hint)
        self.btn_export_events = QPushButton("진단 기록 저장…")
        self.btn_export_events.clicked.connect(self.on_export_events_jsonl)
        self._credential_host = QWidget(self)
        cred_layout = QVBoxLayout(self._credential_host)
        intro = QLabel(
            "모의·실전 로그인 정보는 기본 숨김입니다. 입력·변경은 상단 「설정」 또는 메뉴 「환경」을 이용하세요. "
            "고급 사용자만 이 블록을 펼칩니다.",
        )
        intro.setWordWrap(True)

        row_pf = QHBoxLayout()
        row_pf.addWidget(QLabel("투자 구분 (잔고·주문·시세에 적용)"))
        self.profile = QComboBox()
        self.profile.addItem("모의투자", ProfileKind.PAPER.value)
        self.profile.addItem("실전투자", ProfileKind.LIVE.value)
        self.profile.blockSignals(True)
        startup = self._gui_settings.startup_profile_kind
        self.profile.setCurrentIndex(1 if startup == ProfileKind.LIVE.value else 0)
        self.profile.blockSignals(False)
        row_pf.addWidget(self.profile)
        row_pf.addStretch(1)
        cred_layout.addWidget(intro)
        cred_layout.addLayout(row_pf)

        grp_p = QGroupBox("모의투자")
        form_p = QFormLayout(grp_p)
        self.paper_base_url = QLineEdit()
        self.paper_base_url.setPlaceholderText(DEFAULT_KIS_PAPER_BASE_URL_STR)
        self.paper_app_key = QLineEdit()
        self.paper_app_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.paper_app_secret = QLineEdit()
        self.paper_app_secret.setEchoMode(QLineEdit.EchoMode.Password)
        form_p.addRow(QLabel("서버 주소(URL)"), self.paper_base_url)
        form_p.addRow(QLabel("앱 키"), self.paper_app_key)
        form_p.addRow(QLabel("앱 시크릿(App Secret, 계좌 비밀번호 아님)"), self.paper_app_secret)

        grp_l = QGroupBox("실전투자")
        form_l = QFormLayout(grp_l)
        self.live_base_url = QLineEdit()
        self.live_base_url.setPlaceholderText(DEFAULT_KIS_LIVE_BASE_URL_STR)
        self.live_app_key = QLineEdit()
        self.live_app_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.live_app_secret = QLineEdit()
        self.live_app_secret.setEchoMode(QLineEdit.EchoMode.Password)
        form_l.addRow(QLabel("서버 주소(URL)"), self.live_base_url)
        form_l.addRow(QLabel("앱 키"), self.live_app_key)
        form_l.addRow(QLabel("앱 시크릿(App Secret, 계좌 비밀번호 아님)"), self.live_app_secret)
        cred_layout.addWidget(grp_p)
        cred_layout.addWidget(grp_l)

        self._vault_path_label = QLabel()
        self._vault_path_label.setWordWrap(True)
        cred_layout.addWidget(self._vault_path_label)

        vault_row = QHBoxLayout()
        self.btn_fernet_key = QPushButton("암호화 보안키 만들기 · 이 PC에 저장")
        self.btn_fernet_key.setToolTip(
            "로그인 정보를 파일로 저장할 때 쓰는 보안 키입니다. 만들면 사용자 폴더의 설정 파일에 기록합니다.",
        )
        self.btn_fernet_key.clicked.connect(self.on_generate_fernet_key)
        vault_row.addWidget(self.btn_fernet_key)
        self.btn_vault_save = QPushButton("입력한 로그인 정보 암호 저장 · 화면에 다시 채우기")
        self.btn_vault_save.setToolTip(
            "모의·실전 정보를 한 파일에 암호로 저장하고, 필요할 때 폼으로 불러옵니다.",
        )
        self.btn_vault_save.clicked.connect(self.on_save_credentials_to_encrypted_vault)
        vault_row.addWidget(self.btn_vault_save)
        vault_row.addStretch(1)
        cred_layout.addLayout(vault_row)
        show_creds_env = os.environ.get("AST_GUI_SHOW_CREDS_PANEL", "").strip().lower()
        self._credential_host.setVisible(show_creds_env in ("1", "true", "yes", "on"))
        layout.addWidget(self._credential_host)

        header = QHBoxLayout()
        self._profile_status = QLabel()
        self._profile_status.setTextFormat(Qt.TextFormat.RichText)
        self._profile_status.setWordWrap(True)
        header.addWidget(self._profile_status, stretch=1)
        btn_open_env = QPushButton("설정…")
        btn_open_env.setToolTip("계좌번호, 증권 앱 로그인 정보, 모의·실전 선택을 한곳에서 바꿉니다.")
        btn_open_env.clicked.connect(lambda: self.open_settings())
        header.addWidget(btn_open_env)
        layout.addLayout(header)

        self._banner = QLabel()
        self._banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._banner)

        self.btn_ping = QPushButton("증권사 연결 확인")
        self.btn_ping.clicked.connect(self.on_ping_token)
        layout.addWidget(self.btn_ping)

        # Legacy fields (tests/order paths); not shown — use account_combo instead.
        self.cano = QLineEdit(self._gui_settings.account_cano)
        self.acnt_prdt = QLineEdit(self._gui_settings.account_acnt_prdt_cd or "01")

        acc = QHBoxLayout()
        acc.addWidget(QLabel("계좌"))
        self.account_combo = QComboBox()
        self.account_combo.setMinimumWidth(160)
        self.account_combo.currentIndexChanged.connect(self._on_account_combo_changed)
        acc.addWidget(self.account_combo, stretch=1)
        btn_acc_refresh = QPushButton("계좌 목록")
        btn_acc_refresh.setToolTip("secrets·설정에서 계좌 목록을 다시 불러옵니다.")
        btn_acc_refresh.clicked.connect(self.refresh_account_combo)
        acc.addWidget(btn_acc_refresh)
        layout.addLayout(acc)
        self.refresh_account_combo()

        self.btn_bal = QPushButton("통합잔고 조회")
        self.btn_bal.clicked.connect(self.on_balance)
        layout.addWidget(self.btn_bal)

        layout.addWidget(QLabel("수동 주문 (수량·가격을 확인한 뒤 주문합니다)"))

        oh = QHBoxLayout()
        self.sym = QLineEdit("005930")
        oh.addWidget(QLabel("종목코드"))
        oh.addWidget(self.sym)
        self.qty = QLineEdit("1")
        oh.addWidget(QLabel("수량"))
        oh.addWidget(self.qty)
        self.px = QLineEdit("70000")
        oh.addWidget(QLabel("가격"))
        oh.addWidget(self.px)
        layout.addLayout(oh)

        ob = QHBoxLayout()
        self.btn_buy = QPushButton("매수")
        self.btn_sell = QPushButton("매도")
        self.btn_buy.clicked.connect(lambda: self.on_order(OrderSide.BUY))
        self.btn_sell.clicked.connect(lambda: self.on_order(OrderSide.SELL))
        ob.addWidget(self.btn_buy)
        ob.addWidget(self.btn_sell)
        layout.addLayout(ob)

        self._home_dashboard: QWidget | None = None

        self.lbl_order_notional = QLabel("예상 주문금액: —")
        self.lbl_order_notional.setObjectName("orderNotionalHint")
        layout.addWidget(self.lbl_order_notional)

        krw_row = QHBoxLayout()
        self.order_amt_krw = QLineEdit()
        self.order_amt_krw.setPlaceholderText("목표 금액(원, 정수)")
        krw_row.addWidget(QLabel("금액기준"))
        krw_row.addWidget(self.order_amt_krw)
        self.btn_fill_qty_from_krw = QPushButton("금액→수량 채우기(지정가 기준)")
        self.btn_fill_qty_from_krw.clicked.connect(self.on_fill_qty_from_notional_krw)
        krw_row.addWidget(self.btn_fill_qty_from_krw)
        layout.addLayout(krw_row)

        for w in (self.sym, self.qty, self.px):
            w.textChanged.connect(self._refresh_order_notional_hint)

        layout.addWidget(QLabel("최근 주문·조회 요약"))
        self.log_table = QTableWidget(0, 4)
        self.log_table.setHorizontalHeaderLabels(["시각", "투자 구분", "내역", "요약"])
        self.log_table.horizontalHeader().setStretchLastSection(True)
        self.log_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.log_table)

        self.profile.currentTextChanged.connect(self._on_profile_combo_changed)
        self._sync_profile_status()

        os.environ["AST_ARTIFACT_DIR"] = str(self._artifact_path().expanduser().resolve())
        _async_gui.run_blocking(
            self._addon_host.startup(AddonContext(profile_kind=self.current_profile_kind(), extra={})),
        )
        self.refresh_banner()
        self.reload_log()
        self._refresh_vault_path_hint()
        self._autoload_vault_if_configured()
        self._refresh_order_notional_hint()

    def attach_home_dashboard(self, panel: QWidget | None) -> None:
        """현황 탭이 잔고 스냅샷을 받을 수 있게 연결."""

        self._home_dashboard = panel

    @property
    def orchestrator(self) -> ModeOrchestrator:
        return self._orchestrator

    @property
    def quote_port(self) -> KisQuotePort | None:
        return self._quote_port

    def attach_quote_port(self, port: KisQuotePort, footer: TierFooter | None = None) -> None:
        self._quote_port = port
        self._tier_footer = footer
        self.refresh_tier_footer()

    def _quote_age_sec(self, symbol: str) -> float | None:
        if self._quote_port is None:
            return None
        return self._quote_port.age_sec(symbol)

    def refresh_tier_footer(self, symbol: str | None = None) -> None:
        if self._quote_port is None or self._tier_footer is None:
            return
        sym = symbol or self._quote_port.last_symbol or None
        tier = self._quote_port.current_tier(sym)
        self._tier_footer.set_tier(tier, detail=self._quote_port.footer_detail(sym))

    async def _live_order_confirm(self, _intent: StockOrderIntent, _side: OrderSide) -> bool:
        confirm = QMessageBox.question(
            self,
            "실계좌",
            f"{_side.value.upper()} 주문 실행 — 증권 시스템에 전송됩니다. 계속할까요?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        return confirm == QMessageBox.StandardButton.Yes

    def request_demo_ai_proposal(self) -> bool:
        result = self._orchestrator.on_mode_action(
            TradingMode.AI,
            ModeActionDTO(action="request_inference", payload={}),
        )
        return result.ok

    def approve_ai_request(self, request_id) -> bool:
        from uuid import UUID

        if not isinstance(request_id, UUID):
            request_id = UUID(str(request_id))
        try:
            self._orchestrator.on_mode_action(
                TradingMode.AI,
                ModeActionDTO(
                    action="approve",
                    payload={"request_id": str(request_id), "channel": "gui"},
                ),
            )
        except ValueError:
            return False
        dto = self._approval_gate.get(request_id)
        return dto is not None and dto.status == "APPROVED"

    def reject_ai_request(self, request_id, *, reason: str) -> bool:
        from uuid import UUID

        if not isinstance(request_id, UUID):
            request_id = UUID(str(request_id))
        try:
            self._approval_gate.reject(request_id, reason)
        except ValueError:
            return False
        dto = self._approval_gate.get(request_id)
        return dto is not None and dto.status == "REJECTED"

    def sync_symbol_and_price_hint(self, symbol: str, price_hint: int | None) -> None:
        sym = symbol.strip()
        if sym:
            self.sym.setText(sym)
        if price_hint is not None and price_hint > 0:
            self.px.setText(str(price_hint))

    def recent_trading_events(self, *, limit: int = 120) -> list:
        return self._store.recent(limit)

    def _refresh_order_notional_hint(self) -> None:
        try:
            q = int(self.qty.text().replace(",", "").strip())
            px = int(self.px.text().replace(",", "").strip())
            if q <= 0 or px <= 0:
                self.lbl_order_notional.setText("예상 주문금액: —")
                return
            tot = q * px
            self.lbl_order_notional.setText(f"예상 주문금액: ₩{tot:,}")
        except ValueError:
            self.lbl_order_notional.setText("예상 주문금액: —")

    def current_profile_kind(self) -> str:
        data = self.profile.currentData()
        if data in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
            return str(data)
        text = self.profile.currentText()
        return text if text in (ProfileKind.PAPER.value, ProfileKind.LIVE.value) else ProfileKind.PAPER.value

    @staticmethod
    def profile_kind_label(kind: str) -> str:
        return "실전투자" if kind == ProfileKind.LIVE.value else "모의투자"

    def on_fill_qty_from_notional_krw(self) -> None:
        raw = self.order_amt_krw.text().replace(",", "").strip()
        try:
            krw = int(raw)
            px = int(self.px.text().replace(",", "").strip())
        except ValueError:
            QMessageBox.warning(self, "금액·가격", "목표 금액과 지정가가 올바른 정수인지 확인하세요.")
            return
        if krw <= 0:
            QMessageBox.warning(self, "금액", "목표 금액은 양수 정수여야 합니다.")
            return
        if px <= 0:
            QMessageBox.warning(self, "가격", "지정가는 양수 정수여야 합니다.")
            return
        qty = krw // px
        if qty <= 0:
            QMessageBox.warning(self, "수량", "지정가가 목표 금액보다 커 산출 수량이 0입니다.")
            return
        self.qty.setText(str(qty))
        self._refresh_order_notional_hint()

    def reload_gui_settings(self) -> None:
        """HTS 환경 대화상자 등에서 저장 후 메모리 상 설정을 다시 읽는다."""

        self._gui_settings = load_gui_settings()

    def _sync_profile_status(self) -> None:
        k = self.current_profile_kind()
        self._profile_status.setText(
            f"현재 투자 구분: <b>{self.profile_kind_label(k)}</b> · 메뉴 「투자 구분」 또는 「설정」에서 전환합니다.",
        )

    def set_profile_kind(self, kind: str) -> None:
        if kind not in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
            return
        self.profile.blockSignals(True)
        idx = self.profile.findData(kind)
        self.profile.setCurrentIndex(idx if idx >= 0 else 0)
        self.profile.blockSignals(False)
        save_startup_profile_kind(kind)
        self._gui_settings.startup_profile_kind = kind
        self.refresh_banner()
        self._sync_profile_status()

    def open_settings(self) -> bool:
        from PySide6.QtWidgets import QDialog

        from gui_desktop.settings_dialog import SettingsDialog, dialog_seed_vault_dict

        gs = load_gui_settings()
        seed_main = self._credentials_from_main_widgets()
        dlg = SettingsDialog(
            self,
            startup_profile_kind=gs.startup_profile_kind,
            seed_vault_doc=dialog_seed_vault_dict(),
            seed_from_main=seed_main or None,
        )
        if dlg.exec() != QDialog.DialogCode.Accepted:
            return False
        self.reload_gui_settings()
        self.profile.blockSignals(True)
        pk = dlg.startup_profile_kind()
        self.profile.setCurrentIndex(1 if pk == ProfileKind.LIVE.value else 0)
        self.profile.blockSignals(False)
        self.refresh_account_combo()
        self.refresh_banner()
        self._sync_profile_status()
        self._load_vault_into_form()
        self._refresh_vault_path_hint()
        return True

    def refresh_account_combo(self) -> None:
        from kis_core.domestic.accounts import KisAccountRef

        select: KisAccountRef | None = None
        cano = self.cano.text().strip()
        prdt = (self.acnt_prdt.text().strip() or "01").strip() or "01"
        if len(cano) == 8 and cano.isdigit() and len(prdt) == 2 and prdt.isdigit():
            select = KisAccountRef(cano=cano, acnt_prdt_cd=prdt)
        populate_account_combo(
            self.account_combo,
            profile_kind=self.current_profile_kind(),
            select=select,
        )
        sync_hidden_account_fields(
            self.account_combo,
            cano_edit=self.cano,
            prdt_edit=self.acnt_prdt,
            persist=False,
        )

    def _on_account_combo_changed(self) -> None:
        sync_hidden_account_fields(
            self.account_combo,
            cano_edit=self.cano,
            prdt_edit=self.acnt_prdt,
            persist=True,
        )

    def _refresh_vault_path_hint(self) -> None:
        u = user_kis_vault_path()
        state = "파일 있음" if u.is_file() else "아직 없음"
        if os.environ.get("AST_KIS_VAULT_KEY", "").strip():
            key_ok = "암호 보안키: 설정됨"
        else:
            key_ok = "암호 보안키: 아직 없음"
        self._vault_path_label.setText(f"암호 저장 파일: {u} · {state} · {key_ok}")

    def on_generate_fernet_key(self) -> None:
        from cryptography.fernet import Fernet

        from gui_desktop.user_dotenv_utils import upsert_flat_dotenv

        raw = Fernet.generate_key().decode("ascii")
        d = QDialog(self)
        d.setWindowTitle("암호화 보안키")
        lay = QVBoxLayout(d)
        lay.addWidget(
            QLabel(
                "이 키는 분실하면 복구할 수 없습니다. 비밀번호 관리자 등에 따로 적어 두세요.\n"
                "「확인」을 누르면 지금 프로그램에 적용하고, 이 PC 사용자 폴더의 설정 파일에 저장합니다.",
            ),
        )
        te = QTextEdit(raw)
        te.setReadOnly(True)
        te.setMinimumWidth(520)
        te.setMaximumHeight(120)
        lay.addWidget(te)
        row = QHBoxLayout()
        btn_copy = QPushButton("클립보드에 복사")

        def _copy() -> None:
            QGuiApplication.clipboard().setText(raw)

        btn_copy.clicked.connect(_copy)
        row.addWidget(btn_copy)
        row.addStretch(1)
        lay.addLayout(row)
        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        lay.addWidget(bb)
        if d.exec() != QDialog.DialogCode.Accepted:
            return
        os.environ["AST_KIS_VAULT_KEY"] = raw
        dest = _default_data_dir() / ".env"
        try:
            upsert_flat_dotenv(dest, {"AST_KIS_VAULT_KEY": raw})
        except OSError as exc:
            QMessageBox.critical(self, "저장", f"설정 파일에 쓰지 못했습니다: {exc}")
            return
        self._refresh_vault_path_hint()
        QMessageBox.information(
            self,
            "보안키",
            f"암호 보안키를 적용했습니다.\n저장 위치:\n{dest}",
        )

    def on_save_credentials_to_encrypted_vault(self) -> None:
        if not os.environ.get("AST_KIS_VAULT_KEY", "").strip():
            QMessageBox.warning(
                self,
                "저장 불가",
                "먼저 「암호화 보안키 만들기 · 이 PC에 저장」으로 보안키를 만들어 주세요.",
            )
            return
        pu = self.paper_base_url.text().strip() or DEFAULT_KIS_PAPER_BASE_URL_STR
        lu = self.live_base_url.text().strip() or DEFAULT_KIS_LIVE_BASE_URL_STR
        pk = self.paper_app_key.text().strip()
        ps = self.paper_app_secret.text().strip()
        lk = self.live_app_key.text().strip()
        ls = self.live_app_secret.text().strip()
        if not pk or not ps or not lk or not ls:
            QMessageBox.warning(
                self,
                "입력",
                "모의·실전 각각 앱 키와 비밀번호를 모두 입력해 주세요.",
            )
            return
        paper_block = {"app_key": pk, "app_secret": ps, "base_url": pu}
        live_block = {"app_key": lk, "app_secret": ls, "base_url": lu}
        uvp = user_kis_vault_path()
        try:
            merged: dict = {
                "schema": 1,
                ProfileKind.PAPER.value: dict(paper_block),
                ProfileKind.LIVE.value: dict(live_block),
            }
            if uvp.is_file():
                old = load_kis_vault(uvp)
                if isinstance(old, dict):
                    deep_merge_vault(old, merged)
                    merged = old
                    merged.setdefault("schema", 1)
            merged[ProfileKind.PAPER.value] = dict(paper_block)
            merged[ProfileKind.LIVE.value] = dict(live_block)
            write_kis_vault(merged, uvp)
        except KisVaultError as exc:
            QMessageBox.critical(self, "저장 오류", str(exc))
            return
        self._load_vault_into_form(path=uvp)
        self._refresh_vault_path_hint()
        self._audit("vault_saved", {"path": str(uvp.resolve())})
        QMessageBox.information(self, "저장 완료", f"암호로 저장했고 화면에 반영했습니다.\n{uvp}")

    def _on_profile_combo_changed(self, _profile_text: str) -> None:
        profile_kind = self.current_profile_kind()
        save_startup_profile_kind(profile_kind)
        self._gui_settings.startup_profile_kind = profile_kind
        self.refresh_account_combo()
        self.refresh_banner()
        self._sync_profile_status()

    def _credential_block(self, kind: str) -> tuple[QLineEdit, QLineEdit, QLineEdit]:
        if kind == ProfileKind.PAPER.value:
            return self.paper_base_url, self.paper_app_key, self.paper_app_secret
        return self.live_base_url, self.live_app_key, self.live_app_secret

    def _credentials_from_main_widgets(self) -> dict[str, dict[str, str]]:
        """메인 창에서 설정 대화로 넘길 paper/live 블록(입력이 하나라도 있을 때만 포함)."""

        out: dict[str, dict[str, str]] = {}
        for kind in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
            url_e, key_e, sec_e = self._credential_block(kind)
            pu = url_e.text().strip()
            pk = key_e.text().strip()
            ps = sec_e.text().strip()
            if pu or pk or ps:
                out[kind] = {"base_url": pu, "app_key": pk, "app_secret": ps}
        return out

    def _persist_account_prefs(self) -> None:
        self._gui_settings = persist_account_fields(cano=self.cano.text(), acnt_prdt_cd=self.acnt_prdt.text())

    def _autoload_vault_if_configured(self) -> None:
        flag = os.environ.get("AST_KIS_AUTOLOAD_VAULT", "1").strip().lower()
        if flag in ("0", "false", "no", "off"):
            return
        self._load_vault_into_form()
        self._refresh_vault_path_hint()

    def _load_vault_into_form(self, *, path: Path | None = None) -> None:
        from kis_core.kis_vault import profile_credentials, resolve_vault_path

        p = path
        if p is None:
            p = resolve_vault_path()
        if p is None or not p.is_file():
            return
        if not os.environ.get("AST_KIS_VAULT_KEY", "").strip():
            return
        try:
            vault = load_kis_vault(p)
            for kind in (ProfileKind.PAPER.value, ProfileKind.LIVE.value):
                cred = profile_credentials(vault, kind=kind)
                url_e, key_e, sec_e = self._credential_block(kind)
                key_e.setText(cred["app_key"])
                sec_e.setText(cred["app_secret"])
                bu = cred.get("base_url")
                if isinstance(bu, str) and bu.strip():
                    url_e.setText(bu.strip())
                else:
                    url_e.clear()
        except KisVaultError as exc:
            QMessageBox.warning(self, "불러오기", str(exc))

    def _artifact_path(self) -> Path:
        raw = self.artifact_dir.text().strip()
        return Path(raw) if raw else _default_data_dir() / "artifacts/demo"

    def on_reload_addons_env(self) -> None:
        os.environ["AST_ARTIFACT_DIR"] = str(self._artifact_path().expanduser().resolve())

        async def doit() -> None:
            await self._addon_host.shutdown()
            await self._addon_host.startup(AddonContext(profile_kind=self.current_profile_kind(), extra={}))

        try:
            _async_gui.run_blocking(doit())
            self._audit("addon_reloaded", {"AST_ARTIFACT_DIR": os.environ["AST_ARTIFACT_DIR"]})
            QMessageBox.information(self, "연동", "예측·연동 기능을 다시 불러왔습니다.")
        except Exception as exc:
            QMessageBox.critical(self, "연동", str(exc))

    def on_train_demo_model(self) -> None:
        try:
            from ml_pipeline.train_demo_model import train_demo
        except ImportError:
            QMessageBox.warning(
                self,
                "연습 모델",
                "예시 학습 기능을 쓰려면 별도 설치가 필요합니다. "
                "개발 안내 또는 설치 목록 문서에서 「ml」 옵션을 확인해 주세요.",
            )
            return

        root = self._artifact_path().expanduser()
        root.mkdir(parents=True, exist_ok=True)

        async def doit() -> None:
            await asyncio.to_thread(lambda: train_demo(out_dir=root, seed=0))
            os.environ["AST_ARTIFACT_DIR"] = str(root.resolve())
            await self._addon_host.shutdown()
            await self._addon_host.startup(AddonContext(profile_kind=self.current_profile_kind(), extra={}))

        try:
            _async_gui.run_blocking(doit())
            self._audit("train_demo_ok", {"out_dir": str(root.resolve())})
            QMessageBox.information(self, "학습", f"저장 위치:\n{root.resolve()}")
        except Exception as exc:
            self._audit("train_demo_failed", {"error": str(exc)})
            QMessageBox.critical(self, "학습", str(exc))

    def on_model_hint(self) -> None:
        root = self._artifact_path().expanduser()
        sj = root / "seed_closes.json"
        snap: dict[str, object] = {}
        if sj.exists():
            snap["closes_json_path"] = str(sj)

        async def collect() -> list[dict[str, object]]:
            ctx = AddonContext(profile_kind=self.current_profile_kind(), extra={})
            merged: list[dict[str, object]] = []
            for a in self._addon_host.addons:
                fn = getattr(a, "propose_action", None)
                if fn is None:
                    continue
                hint = await fn(ctx, snap)
                if hint is not None:
                    merged.append({"addon": getattr(a, "name", "?"), "hint": hint})
            return merged

        try:
            out = _async_gui.run_blocking(collect())
            self._audit("model_hint", {"path": str(root), "n": len(out)})
            QMessageBox.information(self, "제안", json.dumps(out, ensure_ascii=False, indent=2)[:4000])
        except Exception as exc:
            QMessageBox.critical(self, "제안", str(exc))

    def on_export_events_jsonl(self) -> None:
        out = self._prefs.data_dir / "events_export.jsonl"
        try:
            n = self._store.export_jsonl(out)
            self._audit("events_exported", {"path": str(out), "rows": n})
            QMessageBox.information(self, "내보내기", f"{n}건 → {out}")
        except Exception as exc:
            QMessageBox.critical(self, "내보내기", str(exc))

    def refresh_banner(self) -> None:
        if self.current_profile_kind() == ProfileKind.LIVE.value:
            self._banner.setStyleSheet("background:#5c1a1a;color:white;padding:10px;font-weight:bold;")
            self._banner.setText("실계좌 — 주문은 직전에 HTS 등으로 교차 검증할 것.")
        else:
            self._banner.setStyleSheet("background:#163b5c;color:white;padding:10px;font-weight:bold;")
            self._banner.setText("모의투자")

    def build_kis_profile(self) -> KisProfile:
        return self._build_profile_model()

    def _build_profile_model(self) -> KisProfile:
        kind = ProfileKind(self.current_profile_kind())
        url_e, key_e, sec_e = self._credential_block(kind.value)
        raw = url_e.text().strip()
        if not raw:
            raw = DEFAULT_KIS_LIVE_BASE_URL_STR if kind == ProfileKind.LIVE else DEFAULT_KIS_PAPER_BASE_URL_STR
        return KisProfile(
            kind=kind,
            base_url=raw,
            app_key=key_e.text().strip() or "_",
            app_secret=sec_e.text().strip() or "_",
        )

    def on_ping_token(self) -> None:
        try:
            prof = self._build_profile_model()
            prof.validate_host_alignment(relaxed=False)

            async def ping() -> str:
                async with KisHttpClient(prof) as cli:
                    return await cli._tokens.get_access_token()

            tok = _async_gui.run_blocking(ping())
            masked = tok[:6] + "…" if len(tok) > 6 else "…"
            self._audit("connection_ok", {"token_preview": masked})
            QMessageBox.information(
                self,
                "연결",
                "증권 서버와 연결 확인되었습니다. 자세한 응답은 진단 기록에 일부만 남깁니다.",
            )
        except Exception as exc:
            QMessageBox.critical(self, "실패", str(exc))

    def on_balance(self) -> None:
        sync_hidden_account_fields(
            self.account_combo,
            cano_edit=self.cano,
            prdt_edit=self.acnt_prdt,
            persist=False,
        )
        refs = collect_account_refs(profile_kind=self.current_profile_kind())
        if not refs:
            cano_ui = self.cano.text().strip()
            prdt_ui = (self.acnt_prdt.text().strip() or "01").strip() or "01"
            if cano_ui and (len(cano_ui) != 8 or not cano_ui.isdigit()):
                QMessageBox.warning(self, "계좌번호", "8자리 숫자 계좌번호를 입력하세요.")
                return
            if prdt_ui and (len(prdt_ui) != 2 or not prdt_ui.isdigit()):
                QMessageBox.warning(self, "상품코드", "2자리 숫자 상품코드를 입력하세요.")
                return
            QMessageBox.warning(self, "계좌번호", "계좌를 찾지 못했습니다. (설정 또는 secrets.enc 확인)")
            return
        try:
            prof = self._build_profile_model()
            prof.validate_host_alignment(relaxed=False)

            async def doit_one(cano: str, prdt: str) -> dict:
                async with KisHttpClient(prof) as cli:
                    return await inquire_integrated_balance(cli, cano=cano, acnt_prdt_cd=prdt)

            results: list[tuple[str, str, dict]] = []
            for ref in refs:
                out = _async_gui.run_blocking(doit_one(ref.cano, ref.acnt_prdt_cd))
                results.append((ref.cano, ref.acnt_prdt_cd, out))

            self._audit("balance_ok", {"accounts": [r[0] for r in results], "count": len(results)})
            h = getattr(self, "_home_dashboard", None)
            if h is not None:
                apply_fn = getattr(h, "apply_multi_balance_snapshots", None)
                if callable(apply_fn):
                    apply_fn(results)
            QMessageBox.information(self, "잔고", f"조회 완료: {len(results)} 계좌")
        except Exception as exc:
            self._audit("balance_failed", {"error": str(exc)})
            QMessageBox.critical(self, "잔고 조회", str(exc))

    def audit_external(self, event_type: str, payload: dict) -> None:
        """탭 패널(시세 등)에서 감사 로그 테이블에 동일 규약으로 적재."""

        self._audit(event_type, payload)

    def _audit(self, event_type: str, payload: dict) -> None:
        self._store.append(
            profile=self.profile_kind_label(self.current_profile_kind()),
            event_type=event_type,
            payload=payload,
        )
        self.reload_log()

    def reload_log(self) -> None:
        from gui_desktop.history_pn_placeholder import HistoryPnPlaceholder

        rows = self._store.recent(80)
        self.log_table.setRowCount(len(rows))
        for r, ev in enumerate(rows):
            self.log_table.setItem(r, 0, QTableWidgetItem(ev.ts_utc))
            self.log_table.setItem(r, 1, QTableWidgetItem(ev.profile))
            kind_item = QTableWidgetItem(HistoryPnPlaceholder._event_label(ev.event_type))
            kind_item.setData(Qt.ItemDataRole.UserRole, ev.event_type)
            self.log_table.setItem(r, 2, kind_item)
            summary = HistoryPnPlaceholder._payload_summary(ev.event_type, ev.payload)
            self.log_table.setItem(r, 3, QTableWidgetItem(summary))

    def on_order(self, side: OrderSide) -> None:
        try:
            prof = self._build_profile_model()
            prof.validate_host_alignment(relaxed=False)
        except (ProfileMismatchError, KISValidationError, ValueError) as exc:
            QMessageBox.warning(self, "파라미터", str(exc))
            return

        if prof.kind == ProfileKind.LIVE:
            confirm = QMessageBox.question(
                self,
                "실계좌",
                f"{side.value.upper()} 주문 실행 — 증권 시스템에 전송됩니다. 계속할까요?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if confirm != QMessageBox.StandardButton.Yes:
                return

        try:
            qty = int(self.qty.text().strip())
            price = int(self.px.text().strip())
        except ValueError as exc:
            QMessageBox.warning(self, "파라미터", str(exc))
            return

        form = OrderFormDTO(
            symbol=self.sym.text().strip(),
            side="BUY" if side == OrderSide.BUY else "SELL",
            qty=qty,
            price=price,
            profile=self.current_profile_kind(),
        )

        if form.qty <= 0 or form.price <= 0 or not form.symbol.strip():
            pre = self._orchestrator.submit_manual_order(form)
            QMessageBox.warning(self, "주문", "; ".join(pre.validation_errors) or "주문 실패")
            return

        cano = self.cano.text().strip()
        prdt = self.acnt_prdt.text().strip() or "01"
        if len(cano) != 8 or not cano.isdigit():
            QMessageBox.warning(self, "계좌번호", "주문 전에 8자리 계좌번호를 입력했는지 확인하세요.")
            return
        if len(prdt) != 2 or not prdt.isdigit():
            QMessageBox.warning(self, "상품코드", "2자리 상품코드를 입력했는지 확인하세요.")
            return

        try:
            ui = self._order_vm.submit(form)
            if not ui.success:
                QMessageBox.warning(self, "주문", "; ".join(ui.validation_errors) or "주문 실패")
                return
            body = ui.order.raw if ui.order else {}
            QMessageBox.information(self, "응답", json.dumps(body, ensure_ascii=False)[:600])
        except Exception as exc:
            self._audit("order_failed", {"error": str(exc)})
            QMessageBox.critical(self, "주문 오류", str(exc))
