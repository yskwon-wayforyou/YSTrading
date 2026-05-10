from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError as PydanticValidationError
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QGuiApplication
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from addons.host import AddonContext, AddonHost
from event_store.sqlite_store import EventStore
from gui_desktop.async_util import run_blocking
from gui_desktop.gui_settings import (
    load_gui_settings,
    persist_account_fields,
    save_gui_settings,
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
from kis_core.services.order import OrderSide, StockOrderIntent
from kis_core.services.orders import OrderService


@dataclass
class UiPrefs:
    data_dir: Path = Path.home() / ".auto_stock_trading"


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("KIS Manual Trader (MVP)")
        self._prefs = UiPrefs()
        self._prefs.data_dir.mkdir(parents=True, exist_ok=True)
        self._gui_settings = load_gui_settings()
        self._store = EventStore(self._prefs.data_dir / "events.sqlite3")
        self._addon_host = AddonHost()

        menu = self.menuBar()
        nav = menu.addMenu("앱")
        act_settings = QAction("설정…", self)
        act_settings.triggered.connect(self.open_settings)
        nav.addAction(act_settings)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        ar = QHBoxLayout()
        ar.addWidget(QLabel("ML 아티팩트 디렉터리"))
        default_art = Path.home() / ".auto_stock_trading/artifacts/demo"
        self.artifact_dir = QLineEdit(str(default_art))
        ar.addWidget(self.artifact_dir)
        self.btn_art_apply = QPushButton("환경 반영 후 애드온 재시작")
        self.btn_art_apply.clicked.connect(self.on_reload_addons_env)
        ar.addWidget(self.btn_art_apply)
        layout.addLayout(ar)

        ml_row = QHBoxLayout()
        self.btn_train_demo = QPushButton("데모 모델 학습 (합성 종가)")
        self.btn_train_demo.clicked.connect(self.on_train_demo_model)
        ml_row.addWidget(self.btn_train_demo)
        self.btn_model_hint = QPushButton("모델 제안 (seed_closes)")
        self.btn_model_hint.clicked.connect(self.on_model_hint)
        ml_row.addWidget(self.btn_model_hint)
        self.btn_export_events = QPushButton("이벤트 JSONL 내보내기")
        self.btn_export_events.clicked.connect(self.on_export_events_jsonl)
        ml_row.addWidget(self.btn_export_events)
        layout.addLayout(ml_row)

        layout.addWidget(
            QLabel("아래에 모의·실전 키를 각각 입력합니다. API 호출 시 사용할 프로필만 위에서 고릅니다."),
        )

        row_pf = QHBoxLayout()
        row_pf.addWidget(QLabel("현재 API 프로필 — 잔고·주문·연결 테스트에 사용 (재시작 시 유지)"))
        self.profile = QComboBox()
        self.profile.addItems([ProfileKind.PAPER.value, ProfileKind.LIVE.value])
        self.profile.blockSignals(True)
        startup = self._gui_settings.startup_profile_kind
        self.profile.setCurrentIndex(1 if startup == ProfileKind.LIVE.value else 0)
        self.profile.blockSignals(False)
        row_pf.addWidget(self.profile)
        row_pf.addStretch(1)
        layout.addLayout(row_pf)

        grp_p = QGroupBox("모의투자 (paper)")
        form_p = QFormLayout(grp_p)
        self.paper_base_url = QLineEdit()
        self.paper_base_url.setPlaceholderText(DEFAULT_KIS_PAPER_BASE_URL_STR)
        self.paper_app_key = QLineEdit()
        self.paper_app_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.paper_app_secret = QLineEdit()
        self.paper_app_secret.setEchoMode(QLineEdit.EchoMode.Password)
        form_p.addRow(QLabel("REST base URL"), self.paper_base_url)
        form_p.addRow(QLabel("App Key"), self.paper_app_key)
        form_p.addRow(QLabel("App Secret"), self.paper_app_secret)
        layout.addWidget(grp_p)

        grp_l = QGroupBox("실전투자 (live)")
        form_l = QFormLayout(grp_l)
        self.live_base_url = QLineEdit()
        self.live_base_url.setPlaceholderText(DEFAULT_KIS_LIVE_BASE_URL_STR)
        self.live_app_key = QLineEdit()
        self.live_app_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.live_app_secret = QLineEdit()
        self.live_app_secret.setEchoMode(QLineEdit.EchoMode.Password)
        form_l.addRow(QLabel("REST base URL"), self.live_base_url)
        form_l.addRow(QLabel("App Key"), self.live_app_key)
        form_l.addRow(QLabel("App Secret"), self.live_app_secret)
        layout.addWidget(grp_l)

        self._vault_path_label = QLabel()
        self._vault_path_label.setWordWrap(True)
        layout.addWidget(self._vault_path_label)

        vault_row = QHBoxLayout()
        self.btn_fernet_key = QPushButton("암호화 보안키 생성·PC에 저장")
        self.btn_fernet_key.setToolTip(
            "Fernet 키를 만들고 ~/.auto_stock_trading/.env 의 AST_KIS_VAULT_KEY 로 저장합니다.",
        )
        self.btn_fernet_key.clicked.connect(self.on_generate_fernet_key)
        vault_row.addWidget(self.btn_fernet_key)
        self.btn_vault_save = QPushButton("입력한 자격증명을 암호화 볼트에 저장·반영")
        self.btn_vault_save.setToolTip(
            "모의·실전 키를 ~/.auto_stock_trading/kis_vault.enc 에 암호화 저장하고 폼에 다시 읽습니다.",
        )
        self.btn_vault_save.clicked.connect(self.on_save_credentials_to_encrypted_vault)
        vault_row.addWidget(self.btn_vault_save)
        vault_row.addStretch(1)
        layout.addLayout(vault_row)

        self._banner = QLabel()
        self._banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._banner)

        self.btn_ping = QPushButton("연결 테스트 (토큰)")
        self.btn_ping.clicked.connect(self.on_ping_token)
        layout.addWidget(self.btn_ping)

        acc = QHBoxLayout()
        acc.addWidget(QLabel("CANO(8)"))
        self.cano = QLineEdit()
        self.cano.setPlaceholderText("예: 12345678")
        acc.addWidget(self.cano)
        acc.addWidget(QLabel("상품코드(2)"))
        self.acnt_prdt = QLineEdit(self._gui_settings.account_acnt_prdt_cd or "01")
        acc.addWidget(self.acnt_prdt)
        self.cano.setText(self._gui_settings.account_cano)
        self.cano.editingFinished.connect(self._persist_account_prefs)
        self.acnt_prdt.editingFinished.connect(self._persist_account_prefs)
        layout.addLayout(acc)

        self.btn_bal = QPushButton("통합잔고 조회 (스텁 TR/경로)")
        self.btn_bal.clicked.connect(self.on_balance)
        layout.addWidget(self.btn_bal)

        layout.addWidget(QLabel("수동 주문 (TR-ID·바디 필드명은 증권사 문서 확인)"))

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

        layout.addWidget(QLabel("감사 로그"))
        self.log_table = QTableWidget(0, 4)
        self.log_table.setHorizontalHeaderLabels(["시각", "프로필", "종류", "요약"])
        self.log_table.horizontalHeader().setStretchLastSection(True)
        self.log_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.log_table)

        self.profile.currentTextChanged.connect(self._on_profile_combo_changed)

        os.environ["AST_ARTIFACT_DIR"] = str(self._artifact_path().expanduser().resolve())
        run_blocking(self._addon_host.startup(AddonContext(profile_kind=self.profile.currentText(), extra={})))
        self.refresh_banner()
        self.reload_log()
        self._refresh_vault_path_hint()
        self._autoload_vault_if_configured()

    def open_settings(self) -> None:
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
            return
        self._gui_settings.startup_profile_kind = dlg.startup_profile_kind()
        save_gui_settings(self._gui_settings)
        self.profile.blockSignals(True)
        self.profile.setCurrentIndex(1 if self._gui_settings.startup_profile_kind == ProfileKind.LIVE.value else 0)
        self.profile.blockSignals(False)
        save_startup_profile_kind(self.profile.currentText())
        self.refresh_banner()
        self._load_vault_into_form()
        self._refresh_vault_path_hint()

    def _refresh_vault_path_hint(self) -> None:
        u = user_kis_vault_path()
        state = "파일 있음" if u.is_file() else "아직 없음"
        if os.environ.get("AST_KIS_VAULT_KEY", "").strip():
            key_ok = "보안키 로드됨"
        else:
            key_ok = "보안키 없음(AST_KIS_VAULT_KEY)"
        self._vault_path_label.setText(f"암호화 볼트: {u} · {state} · {key_ok}")

    def on_generate_fernet_key(self) -> None:
        from cryptography.fernet import Fernet

        from gui_desktop.user_dotenv_utils import upsert_flat_dotenv

        raw = Fernet.generate_key().decode("ascii")
        d = QDialog(self)
        d.setWindowTitle("암호화 보안키 (Fernet)")
        lay = QVBoxLayout(d)
        lay.addWidget(
            QLabel(
                "이 키는 복구 불가입니다. 비밀번호 관리자에 백업하세요.\n"
                "「확인」을 누르면 현재 앱에 적용하고 ~/.auto_stock_trading/.env 에 저장합니다.",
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
        dest = Path.home() / ".auto_stock_trading" / ".env"
        try:
            upsert_flat_dotenv(dest, {"AST_KIS_VAULT_KEY": raw})
        except OSError as exc:
            QMessageBox.critical(self, "저장", f".env 쓰기 실패: {exc}")
            return
        self._refresh_vault_path_hint()
        QMessageBox.information(
            self,
            "보안키",
            f"AST_KIS_VAULT_KEY 를 적용했습니다.\n저장 위치: {dest}",
        )

    def on_save_credentials_to_encrypted_vault(self) -> None:
        if not os.environ.get("AST_KIS_VAULT_KEY", "").strip():
            QMessageBox.warning(
                self,
                "볼트",
                "먼저 「암호화 보안키 생성·PC에 저장」으로 Fernet 키를 만드세요.",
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
                "모의·실전 각각 App Key / App Secret 을 모두 입력하세요.",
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
            QMessageBox.critical(self, "볼트", str(exc))
            return
        self._load_vault_into_form(path=uvp)
        self._refresh_vault_path_hint()
        self._audit("vault_saved", {"path": str(uvp.resolve())})
        QMessageBox.information(self, "볼트", f"암호화 저장 후 폼에 반영했습니다.\n{uvp}")

    def _on_profile_combo_changed(self, profile_text: str) -> None:
        save_startup_profile_kind(profile_text)
        self._gui_settings.startup_profile_kind = profile_text
        self.refresh_banner()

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
            QMessageBox.warning(self, "볼트 불러오기", str(exc))

    def _artifact_path(self) -> Path:
        raw = self.artifact_dir.text().strip()
        return Path(raw) if raw else Path.home() / ".auto_stock_trading/artifacts/demo"

    def on_reload_addons_env(self) -> None:
        os.environ["AST_ARTIFACT_DIR"] = str(self._artifact_path().expanduser().resolve())

        async def doit() -> None:
            await self._addon_host.shutdown()
            await self._addon_host.startup(AddonContext(profile_kind=self.profile.currentText(), extra={}))

        try:
            run_blocking(doit())
            self._audit("addon_reloaded", {"AST_ARTIFACT_DIR": os.environ["AST_ARTIFACT_DIR"]})
            QMessageBox.information(self, "애드온", "재시작했습니다.")
        except Exception as exc:
            QMessageBox.critical(self, "애드온", str(exc))

    def on_train_demo_model(self) -> None:
        try:
            from ml_pipeline.train_demo_model import train_demo
        except ImportError:
            QMessageBox.warning(
                self,
                "ML",
                'scikit-learn 등이 필요합니다: pip install -e ".[ml]"',
            )
            return

        root = self._artifact_path().expanduser()
        root.mkdir(parents=True, exist_ok=True)

        async def doit() -> None:
            await asyncio.to_thread(lambda: train_demo(out_dir=root, seed=0))
            os.environ["AST_ARTIFACT_DIR"] = str(root.resolve())
            await self._addon_host.shutdown()
            await self._addon_host.startup(AddonContext(profile_kind=self.profile.currentText(), extra={}))

        try:
            run_blocking(doit())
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
            ctx = AddonContext(profile_kind=self.profile.currentText(), extra={})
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
            out = run_blocking(collect())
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
        if self.profile.currentText() == ProfileKind.LIVE.value:
            self._banner.setStyleSheet("background:#5c1a1a;color:white;padding:10px;font-weight:bold;")
            self._banner.setText("실계좌 — 주문은 직전에 HTS 등으로 교차 검증할 것.")
        else:
            self._banner.setStyleSheet("background:#163b5c;color:white;padding:10px;font-weight:bold;")
            self._banner.setText("모의투자")

    def _build_profile_model(self) -> KisProfile:
        kind = ProfileKind(self.profile.currentText())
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

            tok = run_blocking(ping())
            masked = tok[:6] + "…" if len(tok) > 6 else "…"
            self._audit("connection_ok", {"token_preview": masked})
            QMessageBox.information(self, "토큰", "발급 성공 — 로그는 일부만 저장")
        except Exception as exc:
            QMessageBox.critical(self, "실패", str(exc))

    def on_balance(self) -> None:
        cano = self.cano.text().strip()
        prdt = self.acnt_prdt.text().strip()
        if len(cano) != 8 or not cano.isdigit():
            QMessageBox.warning(self, "CANO", "8자리 숫자 계좌번호를 입력하세요.")
            return
        if len(prdt) != 2 or not prdt.isdigit():
            QMessageBox.warning(self, "상품코드", "2자리 숫자 상품코드를 입력하세요.")
            return
        try:
            prof = self._build_profile_model()
            prof.validate_host_alignment(relaxed=False)

            async def doit() -> dict:
                async with KisHttpClient(prof) as cli:
                    return await inquire_integrated_balance(cli, cano=cano, acnt_prdt_cd=prdt)

            out = run_blocking(doit())
            self._audit("balance_ok", {"preview": str(out)[:2000]})
            QMessageBox.information(self, "잔고", json.dumps(out, ensure_ascii=False)[:1200])
        except Exception as exc:
            self._audit("balance_failed", {"error": str(exc)})
            QMessageBox.critical(self, "잔고 조회", str(exc))

    def _audit(self, event_type: str, payload: dict) -> None:
        self._store.append(
            profile=self.profile.currentText(),
            event_type=event_type,
            payload=payload,
        )
        self.reload_log()

    def reload_log(self) -> None:
        rows = self._store.recent(80)
        self.log_table.setRowCount(len(rows))
        for r, ev in enumerate(rows):
            self.log_table.setItem(r, 0, QTableWidgetItem(ev.ts_utc))
            self.log_table.setItem(r, 1, QTableWidgetItem(ev.profile))
            self.log_table.setItem(r, 2, QTableWidgetItem(ev.event_type))
            self.log_table.setItem(r, 3, QTableWidgetItem(json.dumps(ev.payload, ensure_ascii=False)[:800]))

    def on_order(self, side: OrderSide) -> None:
        try:
            prof = self._build_profile_model()
            prof.validate_host_alignment(relaxed=False)
            intent = StockOrderIntent(
                symbol=self.sym.text().strip(),
                quantity=int(self.qty.text().strip()),
                limit_price=int(self.px.text().strip()),
            )
        except (ProfileMismatchError, KISValidationError, ValueError, PydanticValidationError) as exc:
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

        async def doit() -> dict:
            async with KisHttpClient(prof) as cli:
                svc = OrderService(client=cli)
                if prof.kind == ProfileKind.PAPER:
                    tr_buy, tr_sell = "VTTC0802U", "VTTC0801U"
                else:
                    tr_buy, tr_sell = "TTTC0802U", "TTTC0801U"

                async def live_ok(_intent: StockOrderIntent, _s: OrderSide) -> bool:
                    return True

                return await svc.place_cash_limit(
                    intent,
                    side,
                    tr_buy=tr_buy,
                    tr_sell=tr_sell,
                    live_confirm=live_ok if prof.kind == ProfileKind.LIVE else None,
                )

        try:
            reply = run_blocking(doit())
            self._audit("order_response", {"path": "/uapi/domestic-stock/v1/trading/order-cash", "body": reply})
            QMessageBox.information(self, "응답", json.dumps(reply, ensure_ascii=False)[:600])
        except Exception as exc:
            self._audit("order_failed", {"error": str(exc)})
            QMessageBox.critical(self, "주문 오류", str(exc))


def main() -> None:
    from gui_desktop.env_bootstrap import default_dotenv_search_paths, load_optional_dotenv

    load_optional_dotenv(default_dotenv_search_paths())
    app = QApplication([])
    mw = MainWindow()
    mw.resize(900, 600)
    mw.show()
    raise SystemExit(app.exec())
