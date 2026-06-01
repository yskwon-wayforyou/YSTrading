# YSTrading

한국투자증권 Open API 연동 **개인 주식 트레이딩** 데스크톱 GUI(PySide6), 모의/실전 프로필, 이벤트 로그·ML·Android 연동.

## 시작

```bash
pip install -e ".[gui]"      # 학습 포함: pip install -e ".[gui,ml]"
yst-gui                      # 또는 stock-gui (별칭)
```

사용자 데이터(설정·볼트·이벤트): `~/.YSTrading` (기존 `~/.auto_stock_trading` 이 있으면 자동 인식)

## 문서

| 구분 | 링크 |
|------|------|
| **구조 설계 (워크플로 Phase 1~6)** | [docs/DESIGN-INTEGRATED.md](docs/DESIGN-INTEGRATED.md) |
| **운영·유의사항(필독)** | [doc/10-operational-notes-ko.md](doc/10-operational-notes-ko.md) |
| **요구사항·품질 속성 통합** | [doc/12-requirements-and-quality-attributes-ko.md](doc/12-requirements-and-quality-attributes-ko.md) |
| 요구사항·로드맵 | [doc/01-requirements.md](doc/01-requirements.md) |
| 레거시 아키텍처 개요 | [doc/02-architecture.md](doc/02-architecture.md) |
| KIS 연동 | [doc/03-kis-integration.md](doc/03-kis-integration.md) |
| HTS UI·기능 설계 | [doc/11-hts-ui-and-features-ko.md](doc/11-hts-ui-and-features-ko.md) |

자격증명·볼트: [credentials/README.md](credentials/README.md) · 명령 `kis-vault`

## 저장소

GitHub: [YSTrading](https://github.com/yskwon-wayforyou/YSTrading)
