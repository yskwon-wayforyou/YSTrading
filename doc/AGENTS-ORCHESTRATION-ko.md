# 에이전트 오케스트레이션 · 작업 순서

> **목적**: 기획(HTS)·UI 디자인·구현·테스트 에이전트가 동일한 근거 문서를 참조하도록 순서와 산출물 저장 위치를 고정한다.

## 1. 진행 순서 (표준 파이프라인)

다음 순서를 권장한다. **먼저 문서 고정 → 구현 → 자동 테스트·리포트 → 수정 → 재테스트.**

1. **기획 에이전트**: [agent-prompts/agent-hts-planning-system-ko.md](agent-prompts/agent-hts-planning-system-ko.md). 레포 초안 **[25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md)** 또는 스프린트별 **[28-plan-cycle2-product-improvement-ko.md](28-plan-cycle2-product-improvement-ko.md)** 등 계획 문서를 확정한다.
2. **디자인 에이전트**: [agent-prompts/agent-ui-design-system-ko.md](agent-prompts/agent-ui-design-system-ko.md). 기준 스펙 **[26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md)** + 스프린트 델타 **[29-design-cycle2-product-improvement-ko.md](29-design-cycle2-product-improvement-ko.md)**.
3. **테스트 에이전트**: [agent-prompts/agent-test-qa-system-ko.md](agent-prompts/agent-test-qa-system-ko.md). 매트릭스 **[27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md)** + 스프린트별 계획·**실행 리포트** **[30-test-cycle2-plan-report-ko.md](30-test-cycle2-plan-report-ko.md)** 에 테스트 ID·Given/When/Then·실패·재실행을 기록한다.
4. **구현(코딩 에이전트)**: 위 문서·Tier 한계([11](11-hts-ui-and-features-ko.md), [03](03-kis-integration.md))에만 맞춘다.
5. **테스트 실행 및 리포트**: CI 또는 로컬 `pytest` 결과를 §3에 반영한다.
6. **실패 수정 → 재테스트**: §4·§5 갱신 후 상품성 추가 요구는 **새 스프린트(plan 문서)** 로 되돌려 1단계부터 반복한다.

## 2. “2분 단위 진행상황 업데이트”에 대해

저장소만으로 **주기적 자동 타임라인(2분)** 을 강제하기는 어렵다. 아래 중 하나를 권장한다.

- **대화/Plan 모드**: 사람이 2분마다 “진행 메모”만 추가한다.
- **PR**: 커밋 단위로 체크박스 `[ ] API 연동` 형태를 본문에 유지한다.
- **CI**: 테스트·린트는 푸시 단위로만 상태가 갱신된다 (`doc/06-testing-strategy.md`).

## 3. 문서 색인

| 문서 | 역할 |
|------|------|
| [agent-prompts/agent-hts-planning-system-ko.md](agent-prompts/agent-hts-planning-system-ko.md) | HTS 기획 에이전트 시스템 프롬프트 |
| [agent-prompts/agent-ui-design-system-ko.md](agent-prompts/agent-ui-design-system-ko.md) | UI 디자인 에이전트 시스템 프롬프트 |
| [agent-prompts/agent-test-qa-system-ko.md](agent-prompts/agent-test-qa-system-ko.md) | 테스트/QA 에이전트 시스템 프롬프트 |
| [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md) | IA·요구사항(신한 레퍼런스 패턴, 법적 한계 명시) |
| [26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md) | 토큰·컴포넌트 룩앤필 |
| [27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md) | 기능 ↔ 테스트 ID 매핑 |
| [28-plan-cycle2-product-improvement-ko.md](28-plan-cycle2-product-improvement-ko.md) | 사이클 II 기획(AC·MoSCoW) |
| [29-design-cycle2-product-improvement-ko.md](29-design-cycle2-product-improvement-ko.md) | 사이클 II 디자인 델타 |
| [30-test-cycle2-plan-report-ko.md](30-test-cycle2-plan-report-ko.md) | 사이클 II 테스트·실행 리포트 |

## 4. 법적·브랜드 주의

“신한증권 HTS와 **동일한** UI”를 목표로 할 수 없다. **공개 UX 패턴**(정보 밀도, 레이아웃 조류)만 레퍼런스하고, **색상·로고·고유 화면 구성**은 본 프로젝트 자산으로 재구현한다. 에이전트 프롬프트에도 포함되어 있다.
