# auto-stock-trading

한국투자증권 Open API 연동 **수동 주문 데스크톱 GUI**(PySide6), 모의/실전 프로필, 이벤트 로그·ML 데모·암호화 자격증명 볼트.

## 시작

```bash
pip install -e ".[gui]"      # 학습 포함: pip install -e ".[gui,ml]"
stock-gui
```

## 문서

| 구분 | 링크 |
|------|------|
| **운영·유의사항(필독)** | [doc/10-operational-notes-ko.md](doc/10-operational-notes-ko.md) |
| 요구사항·로드맵 | [doc/01-requirements.md](doc/01-requirements.md) |
| 아키텍처 | [doc/02-architecture.md](doc/02-architecture.md) |
| KIS 연동 | [doc/03-kis-integration.md](doc/03-kis-integration.md) |
| 보안·UAT | [doc/07-security-and-uat.md](doc/07-security-and-uat.md) |
| HTS UI·기능 설계 | [doc/11-hts-ui-and-features-ko.md](doc/11-hts-ui-and-features-ko.md) |

자격증명·볼트: [credentials/README.md](credentials/README.md) · 명령 `kis-vault`.
