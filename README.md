# YSTrading

한국투자증권 Open API 연동 **개인 주식 트레이딩** 데스크톱 GUI(PySide6), 모의/실전 프로필, 이벤트 로그·ML·Android 연동.

## 시작

```bash
pip install -e ".[gui]"      # 학습 포함: pip install -e ".[gui,ml]"
yst-gui                      # 또는 stock-gui (별칭)
```

사용자 데이터(설정·볼트·이벤트): `~/.YSTrading` (기존 `~/.auto_stock_trading` 이 있으면 자동 인식)

## 설계 문서 (Phase 7–8)

| TraceID | 문서 |
|---------|------|
| IDX-000 | [docs/README.md](docs/README.md) |
| HUB-001 | [통합 설계 허브](docs/HUB-001-DESIGN-INTEGRATED.md) |
| ARC-000 | [통합 아키텍처](docs/ARC-000-architecture.md) |
| REG-001 | [TraceID 레지스트리](docs/REG-001-trace-registry.md) |

구현·테스트: [docs/implementation/](docs/implementation/) · 시나리오 HTML 리포트: [TST-002](docs/implementation/TST-002-scenario-html-report.md)

## 운영·레거시 문서

| 구분 | 링크 |
|------|------|
| 운영·유의사항 | [doc/10-operational-notes-ko.md](doc/10-operational-notes-ko.md) |
| 요구사항·품질 | [doc/12-requirements-and-quality-attributes-ko.md](doc/12-requirements-and-quality-attributes-ko.md) |
| KIS 연동 | [doc/03-kis-integration.md](doc/03-kis-integration.md) |

자격증명·볼트: [credentials/README.md](credentials/README.md) · `kis-vault`

## 저장소

GitHub: [YSTrading](https://github.com/yskwon-wayforyou/YSTrading)
