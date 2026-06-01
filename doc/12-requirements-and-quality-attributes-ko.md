# 12 — 요구사항·품질 속성 통합 정리

> **목적**: `YSTrading` 저장소에 **적용·설계·검증**된 기능 요구사항과 품질 속성(비기능 포함)을 한 문서에서 조회할 수 있게 한다.  
> **근거**: 각 절 끝의 「출처」 및 §7 추적 표. 상세 스펙·AC·테스트 ID는 링크 문서를 따른다.

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 제품 | 한국투자증권(KIS) Open API 연동 **수동 주식 거래 데스크톱 GUI** (PySide6) |
| 프로필 | **`paper`(모의)** / **`live`(실계좌)** — 동일 코드 경로, 실계좌는 제품 스코프 **필수** |
| 확장 | Addon Host로 추론·자동매매 **제안**만; 실행은 RiskGuard·사용자 정책 통과 후 |
| 데이터·ML | 수동 거래 이벤트 → Tier3 학습 데이터; CI/MLOps 훅 |
| 면책 | 교육·개인 개발 참고 구현. 투자 손실·약관·법규 준수는 **사용자 책임** |

**출처**: [01-requirements.md](01-requirements.md) §1·§5, [10-operational-notes-ko.md](10-operational-notes-ko.md) §1

---

## 2. 기능 요구사항

### 2.1 핵심(MVP) — 필수

| ID | 요구사항 | 완료 기준(요약) |
|----|----------|-----------------|
| FR-MVP-01 | 프로필 선택 | `paper` / `live` 명시 선택 후 연결 |
| FR-MVP-02 | 인증·설정 | 앱키·시크릿·계좌 등 로컬 저장(암호화 볼트 권장) |
| FR-MVP-03 | OAuth2 토큰 | 발급·만료 시 갱신(401 시 1회 재시도) |
| FR-MVP-04 | 조회 | 잔고/보유 등 KIS REST 조회 ≥1종 |
| FR-MVP-05 | 수동 주문 | 종목·가격·수량 → 매수/매도; `live` 시 **이중 확인** |
| FR-MVP-06 | 감사 로그 | 주문 요청·응답 메타데이터 구조화·로컬 기록 |

**출처**: [01-requirements.md](01-requirements.md) §3.1, [03-kis-integration.md](03-kis-integration.md), [07-security-and-uat.md](07-security-and-uat.md)

### 2.2 확장(설계·단계 구현)

| ID | 요구사항 | 비고 |
|----|----------|------|
| FR-EXT-01 | Addon Host | `propose_action`만; 실행은 GUI·RiskGuard |
| FR-EXT-02 | 이벤트 스토어 Tier3 | SQLite append-only, export |
| FR-EXT-03 | 오프라인 ML 파이프라인 | lock·아티팩트; GUI는 ML 의존 최소 |
| FR-EXT-04 | HTS급 수동 매매 UI | 탭·시세·차트·TR 레지스트리·설정 네임스페이스 |

**출처**: [01-requirements.md](01-requirements.md) §3.2, [02-architecture.md](02-architecture.md), [11-hts-ui-and-features-ko.md](11-hts-ui-and-features-ko.md)

### 2.3 HTS IA·화면(기획 실행본)

| 화면 ID | 메뉴·탭 | 핵심 기능 | MoSCoW | 데이터 Tier |
|---------|---------|-----------|--------|-------------|
| SCR-HOME | 현황 | 계좌·잔고·미체결·환경 요약 | M | Tier_A |
| SCR-QUOTE | 종목·시세 | 검색·현재가·시세→주문 반영 | M | Tier_A |
| SCR-CHART | 차트 | 일/주/월/분; 초봉은 Tier_B 시만 | M* | Tier_C(시뮬)·B |
| SCR-ORDER | 매매·주문 | 빠른 매매·금액↔수량·이중 확인 | M | Tier_A |
| SCR-MKTINFO | 뉴스·공시 | 플레이스홀더·외부 링크 | S | External |
| SCR-HISTORY | 거래·손익 | 체결·손익(가능 범위)·활동 블래터 | C~M | Tier_A·EventStore |
| SCR-ADV | 매매 고도화 | TR 확장 | 후속 | Tier_A |

**P0 사용자 시나리오**: 모닝 브리핑 → 종목 따라가기 → 플랜 매수 → 정산 트레이스.

**출처**: [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md), [11-hts-ui-and-features-ko.md](11-hts-ui-and-features-ko.md)

### 2.4 사이클 II·III(제품성·구조)

| 스프린트 | 대표 요구 | 수용 기준 예 |
|----------|-----------|--------------|
| **사이클 II** | 현황 KPI·잔고 표, 시세 정규화·주문 반영, 차트 봉 UI, 금액→수량, DART 링크, 활동 블래터 | AC-HOME-01 ~ AC-HIST-01 ([28](28-plan-cycle2-product-improvement-ko.md)) |
| **사이클 III** | ML UI를 「자동 매매 Model」 탭으로 분리, 자격·볼트는 설정 집중, 프로필 메뉴 전환, 지수·환율·관심종목 | AC3-1 ~ AC3-4 ([31](31-plan-cycle3-hts-reorg-ko.md)) |
| **투자자 시나리오** | 현황→판단→실행→기록 흐름, 관심종목·암호 저장 안내 | [35](35-plan-investor-scenarios-ko.md), [36](36-design-investor-scenarios-ko.md) |

### 2.5 배포·플랫폼

| ID | 요구사항 |
|----|----------|
| FR-DEP-01 | Windows: PyInstaller onedir + ZIP; 선택 Inno 설치 프로그램 |
| FR-DEP-02 | macOS: `.app`/ZIP·DMG; 선택 서명·공증 |
| FR-DEP-03 | Android: Debug APK(zip); 네이티브 안내 셸(MVP와 기능 동일 아님) |
| FR-DEP-04 | 사용자 데이터는 `~/.YSTrading` — 설치 경로와 분리 |

**출처**: [09-distribution-deliverables.md](09-distribution-deliverables.md), [01-requirements.md](01-requirements.md) §6 단계 D

### 2.6 데이터·ML 기능

| Tier | 원천 | 요구 |
|------|------|------|
| Tier1 | pykrx 등 | OHLCV·피처·베이스라인 |
| Tier2 | 모의 API 스냅샷 | 실계좌 유사 관측 |
| Tier3 | GUI 이벤트 | `order_request` 등; PII·토큰 마스킹 |

**출처**: [04-data-and-ml.md](04-data-and-ml.md)

---

## 3. 품질 속성 (Quality Attributes)

ISO/IEC 25010 스타일로 **저장소에 명시·구현·검증된** 속성을 묶었다.

### 3.1 보안 (Security)

| 속성 | 기준·구현 | 검증 |
|------|-----------|------|
| 비밀 저장 | Fernet 볼트(`kis_vault.enc`), 키는 `AST_KIS_VAULT_KEY`만(커밋·채팅 금지) | `kis-vault`, [credentials/README](../credentials/README.md) |
| 로그 마스킹 | 시크릿·`access_token`·전체 계좌번호 비기록 | [07](07-security-and-uat.md) §2 |
| CI 시크릿 | GitHub에는 **모의투자용만**; 실계좌 키 금지 | [05](05-ops-cicd-mlops.md) §2 |
| 실계좌 UAT | 확인 배너·최소 금액 주문·감사 로그·평문 잔류 없음 체크리스트 | [07](07-security-and-uat.md) §3 |
| 실전 차단 플래그 | `AST_DISABLE_LIVE` 준수 | [25](25-shinhan-ref-hts-ia-requirements-ko.md) §비기능 |

### 3.2 안전·신뢰성 (Safety & Reliability)

| 속성 | 기준·구현 | 검증 |
|------|-----------|------|
| 프로필 혼선 방지 | `paper` + 실전 URL → `ProfileMismatchError` | NFR-01, TC-P0-01 |
| 실계좌 가드 | 주문 전 확인 대화상자·감사 로그·(선택) 일일 한도 | NFR-02, TC-P0-06, RiskGuard |
| 입력 검증 | 수량·가격 불량 시 KIS 호출 전 차단 | TC-P0-03 |
| 토큰 복구 | 401 → 1회 재발급·재시도 | TC-P0-02 |
| 네트워크 오류 | 타임아웃·5xx → 정책화된 예외/재시도 | TC-P0-04 |
| 단일 코드 경로 | `KisProfile`만 paper/live 분기 | [02-architecture.md](02-architecture.md) §3 |

**식별자**: NFR-01, NFR-02 ([01](01-requirements.md) §4)

### 3.3 테스트 가능성·품질 보증 (Testability)

| 속성 | 기준 | 검증 |
|------|------|------|
| 자동화 범위 | unit · contract · integration(mock/respx); **실계좌 주문 CI 금지** | NFR-03, [06](06-testing-strategy.md) |
| P0 카탈로그 | 프로필·토큰·주문검증·5xx·live 가드 | TC-P0-01 ~ 06 |
| GUI 회귀 | 헤드리스 Qt, `AST_GUI_TABBED=0` 기본, respx·스레드 `asyncio` | [06](06-testing-strategy.md) §4 |
| 기능 매트릭스 | HTS 기능 ↔ 테스트 ID | [27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md) |
| CI | `ruff` + `pytest` (Py 3.11·3.12), ML smoke 분리 잡 | [05](05-ops-cicd-mlops.md), `.github/workflows/ci.yml` |
| 프리즈 회귀 | PyInstaller 빌드 성공; 실행 스모크는 UAT | [09](09-distribution-deliverables.md) §5 |

**식별자**: NFR-03

### 3.4 유지보수성·재현성 (Maintainability & Reproducibility)

| 속성 | 기준 | 검증 |
|------|------|------|
| 패키지 경계 | `kis_core`, `gui_desktop`, `event_store`, `ml_pipeline`, `addons` | [02-architecture.md](02-architecture.md) |
| ML 재현성 | `requirements-ml.lock`, 스냅샷 해시·doc/08 동기 | NFR-04 |
| 문서 추적 | API 버전·운영 유의·에이전트 오케스트레이션 | [03](03-kis-integration.md), [AGENTS-ORCHESTRATION-ko.md](AGENTS-ORCHESTRATION-ko.md) |
| 린트 | `ruff check` / `ruff format --check` | CI |

**식별자**: NFR-04

### 3.5 사용성·접근성 (Usability)

| 속성 | 기준 | 검증 |
|------|------|------|
| 모드 구분 | 모의=블루, 실전=앰버/레드 배너·토큰 | [26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md) |
| 정보 밀도 | KPI 7±2, 카드·표 숫자 포맷(천단위, +/- 부호) | doc/26, doc/29 |
| 데이터 출처 | Tier A/B/C **배지**·지연·시뮬 명시 | [11](11-hts-ui-and-features-ko.md) §1 |
| 키보드 | QTab 기본 Tab 순서; 배너→KPI→테이블→버튼 | doc/25, doc/26 |
| HTS 패리티 | 전용 HTS 100% 미보장 명시 | [11](11-hts-ui-and-features-ko.md) §1 |

### 3.6 성능·가용성 (Performance — 설계 수준)

| 속성 | 기준 | 비고 |
|------|------|------|
| 실시간 | 전용 HTS급 지연·틱 보장 **없음** | WebSocket(Tier_B) 선택 |
| 비동기 UI | 장시간 REST는 상태바 피드백(스피너 문자열) | doc/26 |
| 공개 시장 데이터 | 지수·환율 폴링 — 비공식·지연 가능(면책) | [31](31-plan-cycle3-hts-reorg-ko.md) |

### 3.7 이식성·배포 (Portability)

| 속성 | 기준 |
|------|------|
| OS | Windows amd64, macOS universal, Android Debug(별도 셸) |
| Python | 3.11·3.12 (CI matrix) |
| 번들 | 기본 EXE에 sklearn 풀스택 **미포함**; ML은 별도 설치·full-ml 빌드 옵션 |

### 3.8 준법·라이선스 (Compliance)

| 속성 | 기준 |
|------|------|
| API·데이터 약관 | KIS·KRX·제공자 약관 준수 — 사용자 책임 |
| OSS 고지 | PyInstaller·Qt 등 라이선스 표 — [08](08-opensource-and-data-sources.md) |
| 브랜드 | 신한 등 **브랜드·화면 재현 금지**; 일반 HTS UX 패턴만 참고 | [25](25-shinhan-ref-hts-ia-requirements-ko.md) 서두 |

---

## 4. 비기능 요구사항(NFR) 통합표

| ID | 품질 영역 | 요구 내용 | 검증·구현 앵커 |
|----|-----------|-----------|----------------|
| **NFR-01** | 안전 | paper + 실서버 URL/키 결합 불가 | `kis_core` 프로필 검증, TC-P0-01 |
| **NFR-02** | 안전 | live 주문: 확인·감사 로그·(선택) 일일 한도 | GUI RiskGuard, TC-P0-06 |
| **NFR-03** | 테스트 | mock·모의 API 자동화; live 자동 주문 CI 금지 | pytest, [06](06-testing-strategy.md) |
| **NFR-04** | 재현성 | ML·데이터 lock/해시 고정 | [05](05-ops-cicd-mlops.md), [08](08-opensource-and-data-sources.md) |
| **NFR-05** | 보안 | Fernet 볼트·환경 키·로그 마스킹 | [07](07-security-and-uat.md) |
| **NFR-06** | 사용성 | paper/live 시각 구분·Tier 배지 | [26](26-ui-visual-spec-modern-fintech-ko.md) |
| **NFR-07** | 배포 | 사용자 설정과 바이너리 경로 분리 | [09](09-distribution-deliverables.md) §6 |
| **NFR-08** | 확장성 | Addon은 제안만, v1 자동 주문 기본 OFF | [02](02-architecture.md) §4 |

> NFR-05~08은 본 통합 문서에서 **여러 원본 문서에 흩어진 속성**을 식별하기 위해 부여한 로컬 ID이다. [01-requirements.md](01-requirements.md)의 NFR-01~04와 충돌하지 않으며, 01~04를 우선한다.

---

## 5. 개발 로드맵과 요구 매핑

| 단계 | 범위 | 관련 품질 |
|------|------|-----------|
| **A** 핵심 | kis_core, 조회·주문, RiskGuard | NFR-01~03 |
| **B** 데이터 | EventStore, 감사 UI, export | NFR-04, Tier3 |
| **C** ML | 학습·데모 addon·아티팩트 | NFR-04, 테스트 분리 잡 |
| **D** 배포 | PyInstaller, Inno, DMG, Android APK | NFR-07, 프리즈 스모크 |
| **E** 운영 강화 | 코드 서명·공증(선택) | 보안 UAT |

**출처**: [01-requirements.md](01-requirements.md) §6

---

## 6. 검증 계층 요약

```mermaid
flowchart TB
  subgraph auto [자동_CI]
    Ruff[ruff_lint_format]
    Pytest[pytest_unit_contract_integration_gui]
    MLSmoke[ml_smoke_optional]
  end
  subgraph manual [수동_UAT]
    Paper[paper_parity]
    Live[live_checklist_doc07]
    Freeze[desktop_bundle_launch]
  end
  Ruff --> Pytest
  Pytest --> MLSmoke
  Pytest -.-> manual
```

---

## 7. 추적성 — 원본 문서 인덱스

| 주제 | 문서 |
|------|------|
| 핵심 요구·NFR·로드맵 | [01-requirements.md](01-requirements.md) |
| 아키텍처·품질 경계 | [02-architecture.md](02-architecture.md) |
| KIS API | [03-kis-integration.md](03-kis-integration.md) |
| 데이터·ML | [04-data-and-ml.md](04-data-and-ml.md) |
| CI/CD·MLOps | [05-ops-cicd-mlops.md](05-ops-cicd-mlops.md) |
| 테스트 | [06-testing-strategy.md](06-testing-strategy.md) |
| 보안·UAT | [07-security-and-uat.md](07-security-and-uat.md) |
| 배포 | [09-distribution-deliverables.md](09-distribution-deliverables.md) |
| 운영 통합 | [10-operational-notes-ko.md](10-operational-notes-ko.md) |
| HTS UI | [11-hts-ui-and-features-ko.md](11-hts-ui-and-features-ko.md) |
| IA·HTS 요구 | [25-shinhan-ref-hts-ia-requirements-ko.md](25-shinhan-ref-hts-ia-requirements-ko.md) |
| UI 시각 | [26-ui-visual-spec-modern-fintech-ko.md](26-ui-visual-spec-modern-fintech-ko.md) |
| 테스트 매트릭스 | [27-test-matrix-hts-features-ko.md](27-test-matrix-hts-features-ko.md) |
| 사이클 II~III·투자자 시나리오 | [28](28-plan-cycle2-product-improvement-ko.md)–[31](31-plan-cycle3-hts-reorg-ko.md), [35](35-plan-investor-scenarios-ko.md)–[37](37-test-matrix-investor-scenarios-ko.md) |

---

## 8. 문서 유지

- 기능·NFR 변경 시 **원본 문서(01, 06, 07, 25, 28 등)를 먼저 갱신**한 뒤, 본 §2·§3·§4 표를 동기화한다.
- *버전*: 1.0 · 최초 통합본 (2026-06-01)
