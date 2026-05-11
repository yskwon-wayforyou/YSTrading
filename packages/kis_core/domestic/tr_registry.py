"""국내 주식 REST 경로·모의/실 TR ID 매핑 (개발자 포털 우선 검증).

앱에는 이 모듈을 단일 진입점으로 사용하고, 테스트는 URL·헤더 `tr_id` 로 계약 검증한다.
"""

from __future__ import annotations

from kis_core.config import ProfileKind

# ── Paths (REST suffix after base_url) ─────────────────────────────────────
OAUTH_TOKEN_PATH = "/oauth2/tokenP"
INQUIRE_INTEGRATED_BALANCE_PATH = "/uapi/domestic-stock/v1/trading/inquire-balance"
ORDER_CASH_PATH = "/uapi/domestic-stock/v1/trading/order-cash"
INQUIRE_PRICE_PATH = "/uapi/domestic-stock/v1/quotations/inquire-price"
INQUIRE_DAILY_CCLD_PATH = "/uapi/domestic-stock/v1/trading/inquire-daily-ccld"


def tr_inquire_integrated_balance(kind: ProfileKind) -> str:
    return "VTTC8434R" if kind == ProfileKind.PAPER else "TTTC8434R"


def tr_cash_limit_buy(kind: ProfileKind) -> str:
    return "VTTC0802U" if kind == ProfileKind.PAPER else "TTTC0802U"


def tr_cash_limit_sell(kind: ProfileKind) -> str:
    return "VTTC0801U" if kind == ProfileKind.PAPER else "TTTC0801U"


def tr_inquire_security_price(kind: ProfileKind) -> str:
    """주식 현재가 시세 등 — 포털의 모의·실 분기표를 따라야 한다.

    과거 레퍼런스에서는 동일 거래번호가 많으나 환경에 따라 달라질 수 있다.
    """
    return "FHKST01010100" if kind == ProfileKind.LIVE else "FHKST01010100"


def cash_limit_tr_pair(kind: ProfileKind) -> tuple[str, str]:
    return tr_cash_limit_buy(kind), tr_cash_limit_sell(kind)


def tr_inquire_daily_ccld(kind: ProfileKind) -> str:
    """일별 주문체결 조회 — 모의/실 TR 분기(포털과 대조)."""

    return "VTTC8001R" if kind == ProfileKind.PAPER else "TTTC8001R"
