# 테스트 매트릭스: 투자자 시나리오 (자동)

**근거 문서**: `doc/35-plan-investor-scenarios-ko.md`  
**구현**: `tests/gui/test_investor_scenarios_qt.py`  
**실행**: `pytest tests/gui/test_investor_scenarios_qt.py -q`

모든 케이스는 `main_window_tabs` + respx 모의 서버를 사용한다. 메시지 박스는 noop 또는 Yes 고정.

| TC | 시나리오 ID | 테스트 함수 | 검증 요지 |
|----|-------------|-------------|-----------|
| TC-IVS-01 | IVS-001 | test_ivs_shell_has_seven_tabs | 탭 7개 |
| TC-IVS-02 | IVS-009 | test_ivs_dashboard_balance_fills_holdings | 잔고 표 005930 |
| TC-IVS-03 | IVS-010 | test_ivs_trading_panel_balance_audit | balance_ok 로그 |
| TC-IVS-04 | IVS-005 | test_ivs_paper_connection_ok | connection_ok |
| TC-IVS-05 | IVS-011 | test_ivs_quote_refresh_logs_ok | quote_rest_ok |
| TC-IVS-06 | IVS-015 | test_ivs_quote_apply_updates_trading_fields | sym/px 연동 |
| TC-IVS-07 | IVS-016 | test_ivs_paper_buy_sends_cano_in_json | 본문 CANO |
| TC-IVS-08 | IVS-019 | test_ivs_paper_sell_order_logged | order_response |
| TC-IVS-09 | IVS-021 | test_ivs_order_blocked_when_cano_invalid | 경고 |
| TC-IVS-10 | IVS-012 | test_ivs_watchlist_add_button | 리스트 증가 |
| TC-IVS-11 | IVS-013 | test_ivs_recent_list_after_quote | 최근 조회 |
| TC-IVS-12 | IVS-018 | test_ivs_fill_qty_from_notional_krw | 수량 산출 |
| TC-IVS-13 | IVS-022 | test_ivs_history_refresh_order_filter_shows_order_events | 주문만 필터 |
| TC-IVS-14 | IVS-008 | test_ivs_profile_menu_paper_sync | 배너 모의 |
| TC-IVS-15 | 탐색 | test_ivs_nav_stock_analysis_and_trading | 탭 전환 |
| TC-IVS-16 | 탐색 | test_ivs_nav_all_major_tabs | ML·뉴스·추가 |
| TC-IVS-17 | IVS-009 | test_ivs_market_strip_updates_with_stub | 지수 줄 |
| TC-IVS-18 | 탐색 | test_ivs_file_menu_ping_triggers_connection | 파일 메뉴 |
| TC-IVS-19 | IVS-006 | test_ivs_help_ops_hint_does_not_crash | 도움말 |
| TC-IVS-20 | IVS-006 | test_ivs_help_screen_guide_does_not_crash | 시세 안내 |
| TC-IVS-21 | IVS-004 | test_ivs_hts_environment_dialog_accept | 다이얼로그 |
| TC-IVS-22 | IVS-014 | test_ivs_chart_panel_combo_present | 차트 콤보 |
| TC-IVS-23 | IVS-030 | test_ivs_news_panel_has_open_button | 뉴스 탭 |
| TC-IVS-24 | IVS-026 | test_ivs_order_extras_placeholder_visible | 추가 기능 |
| TC-IVS-25 | — | test_ivs_order_notional_label_updates | 예상 금액 |
| TC-IVS-26 | — | test_ivs_symbol_name_resolves_samsung | 이름→코드 |
| TC-IVS-27 | — | test_ivs_quote_normalizes_short_code_5930 | 5930 |
| TC-IVS-28 | IVS-020 | test_ivs_live_buy_denied_no_http | 실전 No |
| TC-IVS-29 | IVS-020 | test_ivs_live_buy_confirmed_calls_order | 실전 Yes |
| TC-IVS-30 | — | test_ivs_dashboard_kpi_after_balance | KPI 숫자 |
| TC-IVS-31 | — | test_ivs_double_quote_two_audit_events | 시세 두 번 |
| TC-IVS-32 | — | test_ivs_screen_menu_focuses_stock_analysis | 화면 메뉴 |
| TC-IVS-33 | — | test_ivs_trading_buy_then_sell_two_events | 매수·매도 |
| TC-IVS-34 | — | test_ivs_settings_dialog_cancel_preserves_kind | 설정 취소 |

**수동**: `IVS-LIVE-01`~`05`는 `doc/35` 체크리스트로만 수행.
