from kis_core.config import ProfileKind
from kis_core.domestic import tr_registry as tr


def test_tr_cash_limit_pair_paper_matches_legacy() -> None:
    b, s = tr.cash_limit_tr_pair(ProfileKind.PAPER)
    assert b == "VTTC0802U"
    assert s == "VTTC0801U"


def test_tr_cash_limit_pair_live_matches_legacy() -> None:
    b, s = tr.cash_limit_tr_pair(ProfileKind.LIVE)
    assert b == "TTTC0802U"
    assert s == "TTTC0801U"


def test_balance_tr_paper() -> None:
    assert tr.tr_inquire_integrated_balance(ProfileKind.PAPER) == "VTTC8434R"


def test_order_cash_path_constant() -> None:
    assert tr.ORDER_CASH_PATH.endswith("order-cash")
