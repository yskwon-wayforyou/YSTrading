# 08 — 오픈소스·데이터 거버넌스

## 1. 메타데이터

| 필드 | 값 |
|------|-----|
| Last_verified (UTC) | `requirements-ml.lock` 최초 생성일에 맞춰 갱신 |
| Python | 3.11+ (프로젝트 기준) |
| SSOT(lock) | 저장소 루트 [`requirements-ml.lock`](../requirements-ml.lock) |
| 입력 파일 | [`requirements-ml.in`](../requirements-ml.in) |

**규칙**: `requirements-ml.lock`을 변경하는 커밋에는 **반드시** 아래 표의 Resolved version 행과 §3 블록을 **동일 PR**에서 수정한다.

## 2. 직접 의존성 (학습·ETL)

| Component | 역할 | PyPI | Resolved version | License (SPDX) | 비고 |
|-----------|------|------|------------------|----------------|------|
| pykrx | Tier1 OHLCV | `pykrx` | §3 참조 | MIT | §5 데이터 약관 |
| FinRL (선택) | DRL | `finrl` | `requirements-ml.in` 주석 처리 시 미설치 | MIT | Torch 등 무거움 → optional extra |
| Qlib (선택) | 퀀트 연구 | `pyqlib` | 동상 | MIT | [microsoft/qlib](https://github.com/microsoft/qlib) |

## 3. lock과 동일한 해석 버전

아래 블록은 **락파일 빌드 직후** `scripts/sync_doc08_versions.py` 또는 `pip show`로 채운다.

<!-- VERSIONS_START — sync with requirements-ml.lock at repo root -->

| 패키지 | 버전 |
|--------|------|
| `pykrx` | 1.0.51 |
| `pandas` | 2.3.3 |
| `numpy` | 2.0.2 |

<!-- VERSIONS_END -->

## 4. 라이선스 인용

### pykrx (MIT)

설치된 릴리스의 정본: [GitHub LICENSE (raw)](https://raw.githubusercontent.com/sharebook-kr/pykrx/master/LICENSE) — 상용 배포 시 **해당 태그/커밋 permalink**를 내부 SBOM에 기록한다.

MIT 본문(업스트림과 동일할 때 참고용; **연도·저작자 표시는 upstream LICENSE 원문 우선**):

```text
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### FinRL / Qlib

선택 설치 후: 배포 버전의 `METADATA`/Git `LICENSE`·`NOTICE`를 동일하게 보관하고, 변경 시 분기별 리뷰한다.

## 5. 데이터 (Tier1) 약관

- pykrx로 수집한 시세의 **재배포·상업적 2차 이용**은 KRX 및 출처 이용약관을 따른다. 기본 스탠스: **개인 로컬 학습**만, 저장소에는 **소형 샘플**만 커밋한다.

## 6. 분기별 점검

- `requirements-ml.lock` 재생성 → §2 표·§3 블록 갱신 → `torch` 등 대형 transitive 보안 공지 검토 ([05](05-ops-cicd-mlops.md)).
