"""doc/30 TC-C2-U-01, TC-C2-U-02."""

from gui_desktop.balance_summary import normalize_domestic_symbol, summarize_balance_for_ui


def test_normalize_domestic_symbol_examples() -> None:
    assert normalize_domestic_symbol("5930") == "005930"
    assert normalize_domestic_symbol("005930") == "005930"


def test_summarize_balance_for_ui_sample() -> None:
    payload = {
        "rt_cd": "0",
        "output2": {"tot_evlu_amt": "1000", "dnca_tot_amt": "500"},
        "output1": [
            {
                "pdno": "005930",
                "prdt_name": "테스트종목",
                "hldg_qty": "10",
                "pchs_avg_pric": "60000",
                "prpr": "70000",
                "evlu_amt": "700000",
            },
        ],
    }
    kpis, rows = summarize_balance_for_ui(payload)
    assert rows and rows[0]["종목코드"] == "005930"
    assert kpis.get("총평가(추정)") == "1000"
    assert kpis.get("예수금(추정)") == "500"
