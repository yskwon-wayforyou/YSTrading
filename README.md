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
| 에이전트 오케스트레이션 | [doc/AGENTS-ORCHESTRATION-ko.md](doc/AGENTS-ORCHESTRATION-ko.md) |
| HTS IA·요구 (기획 산출) | [doc/25-shinhan-ref-hts-ia-requirements-ko.md](doc/25-shinhan-ref-hts-ia-requirements-ko.md) |
| UI 시각 스펙 (디자인 산출) | [doc/26-ui-visual-spec-modern-fintech-ko.md](doc/26-ui-visual-spec-modern-fintech-ko.md) |
| 테스트 매트릭스 | [doc/27-test-matrix-hts-features-ko.md](doc/27-test-matrix-hts-features-ko.md) |
| 사이클 II 기획(AC) | [doc/28-plan-cycle2-product-improvement-ko.md](doc/28-plan-cycle2-product-improvement-ko.md) |
| 사이클 II 디자인 델타 | [doc/29-design-cycle2-product-improvement-ko.md](doc/29-design-cycle2-product-improvement-ko.md) |
| 사이클 II 테스트·리포트 | [doc/30-test-cycle2-plan-report-ko.md](doc/30-test-cycle2-plan-report-ko.md) |

자격증명·볼트: [credentials/README.md](credentials/README.md) · 명령 `kis-vault`.
