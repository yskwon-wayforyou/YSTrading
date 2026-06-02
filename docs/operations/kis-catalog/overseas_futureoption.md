# KIS OpenAPI — `overseas_futureoption`

출처: [open-trading-api/examples_llm/overseas_futureoption](https://github.com/koreainvestment/open-trading-api/tree/main/examples_llm/overseas_futureoption)

| API ID | 상태 | 앱 화면 | Method | Path | 한글 설명 |
|--------|------|---------|--------|------|-----------|
| `asking_price` | 허브·스텁 | 종목 조회(호가·예정) | — | `—` | — |
| `ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `—` | — |
| `ccnl_notice` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `—` | — |
| `daily_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/daily-ccnl` | — |
| `inquire_asking_price` | 허브·스텁 | 종목 조회(호가) | — | `/uapi/overseas-futureoption/v1/quotations/inquire-asking-price` | — |
| `inquire_ccld` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-ccld` | — |
| `inquire_daily_ccld` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-daily-ccld` | — |
| `inquire_daily_order` | 카탈로그만 | KIS 기능 허브(주문·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-daily-order` | — |
| `inquire_deposit` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-deposit` | — |
| `inquire_period_ccld` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-period-ccld` | — |
| `inquire_period_trans` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-period-trans` | — |
| `inquire_price` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/inquire-price` | — |
| `inquire_psamount` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-psamount` | — |
| `inquire_time_futurechartprice` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/inquire-time-futurechartprice` | — |
| `inquire_time_optchartprice` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/inquire-time-optchartprice` | — |
| `inquire_unpd` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/trading/inquire-unpd` | — |
| `investor_unpd_trend` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/investor-unpd-trend` | — |
| `margin_detail` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/trading/margin-detail` | — |
| `market_time` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/market-time` | — |
| `monthly_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/monthly-ccnl` | — |
| `opt_asking_price` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-asking-price` | — |
| `opt_daily_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-daily-ccnl` | — |
| `opt_detail` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/opt-detail` | — |
| `opt_monthly_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-monthly-ccnl` | — |
| `opt_price` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-price` | — |
| `opt_tick_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-tick-ccnl` | — |
| `opt_weekly_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/opt-weekly-ccnl` | — |
| `order` | 카탈로그만 | KIS 기능 허브(주문·예정) | — | `/uapi/overseas-futureoption/v1/trading/order` | — |
| `order_notice` | 카탈로그만 | KIS 기능 허브(주문·예정) | — | `—` | — |
| `order_rvsecncl` | 허브·스텁 | 매매·주문(정정·예정) | — | `/uapi/overseas-futureoption/v1/trading/order-rvsecncl` | — |
| `search_contract_detail` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/search-contract-detail` | — |
| `search_opt_detail` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/search-opt-detail` | — |
| `stock_detail` | 카탈로그만 | KIS 기능 허브 | — | `/uapi/overseas-futureoption/v1/quotations/stock-detail` | — |
| `tick_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/tick-ccnl` | — |
| `weekly_ccnl` | 카탈로그만 | KIS 기능 허브(시세·예정) | — | `/uapi/overseas-futureoption/v1/quotations/weekly-ccnl` | — |
