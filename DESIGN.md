# LLM Wiki 설계안

상태: 구현 기준 설계  
작성일: 2026-12-19

## 1. 목적과 범위

LLM Wiki는 저장소의 코드와 설정에서 현재 동작하는 도메인 스펙을 추출하고, 근거와 변경 이력을 보존하며, 사람과 LLM이 함께 쓰는 최신 Markdown 지식 문서를 관리한다. 이 문서는 구현 구조와 문서 규약의 기준입니다.

## 2. 참고 글의 핵심 구조

LY Corporation 글에서 설명한 시스템은 다음 세 요소와 두 단계 흐름으로 구성됩니다.

- **코드와 설정**은 현재 동작을 확인하는 주된 근거입니다. 결정 배경은 주석과 제공된 맥락으로 보완합니다.
- **raw**는 모듈별 기준선 스펙과 PR 단위 변경 스펙을 보존합니다. 기존 기록은 덮어쓰지 않습니다.
- **knowledge**는 raw를 도메인 관점에서 통합한 현재 유효 지식입니다. 같은 Markdown 문서를 LLM과 사람이 사용합니다.
- 처음에는 전체 코드에서 기준선을 만들고, 이후 변경을 raw 이력에 누적한 뒤 knowledge를 갱신합니다.
- 추출 Skill, 지식 통합·검사 Workflow, 자동화가 이 흐름을 지원합니다. 모호한 판단과 변경 스펙은 사람의 검토를 거칩니다.

참고 글은 특정 구현을 강제하지 않습니다. 이 설계는 raw/knowledge 분리, 근거 추적, 사람 검증 원칙을 따르고, 독립 로컬 저장소·Codex Skill·정적 사이트·반복 가능한 검사 스크립트 요구사항에 맞춰 구체화합니다.

참고: [LLM Wiki: 코드 기준으로 자동 최신화되는 도메인 지식 SSOT 만들기](https://techblog.lycorp.co.jp/ko/llm-wiki-code-driven-knowledge-ssot)

## 3. 아키텍처

```text
대상 Git 저장소 + 설정 + 제공된 설계 배경
                    │
baseline-spec-extractor (LLM Skill)
                    │
         raw/<domain>/<module>/baseline-spec.md
                    │
knowledge-ingest (LLM 중심 처리 절차)
                    │
        knowledge/<domain>/*.md  ──> 정적 HTML Wiki
                    │
knowledge-lint (기계 검사 + 의미 검토)
```

저장소 자체를 초기 SSOT로 사용합니다. 데이터베이스, 검색 엔진, 사내 Code Search는 필수 구성에 넣지 않습니다. Markdown 파일과 Git 이력만으로 사용할 수 있어야 합니다. 의미 분석 결과는 우선 Markdown/JSON 파일로 관리하고, 정적 사이트에 검색이 필요하면 사이트의 로컬 검색 기능을 사용합니다. 벡터 검색은 문서량과 사용성에 대한 근거가 생긴 뒤 별도로 결정합니다.

### 각 계층의 역할

| 영역 | 담는 내용 | 변경 규칙 |
|---|---|---|
| `raw/` | 코드에서 확인한 사실, 근거 위치, 확인 질문, 기준선과 변경 기록 | 기준선과 승인된 변경 기록은 보존. 정정은 새 기록으로 남김 |
| `knowledge/` | 현재 유효한 정책·데이터·흐름·예외·연동 관계와 raw 출처 | 통합 작업으로 갱신. 충돌과 미확정 사항을 표시 |
| `semantic-analysis/` | 식별자, 별칭, 검색 의도, 문서·모듈·인터페이스 관계 | raw/knowledge의 출처 연결 유지. 파생 결과는 다시 생성 가능 |
| `site/` | Markdown에서 만든 웹 페이지 | 생성물이며 원본 문서로 편집하지 않음 |

코드에서 확인한 사실, 설명 자료에서 얻은 배경, 분석자의 해석을 구분합니다. 추측으로 빈칸을 채우지 않습니다. 코드만으로 알 수 없는 의도는 `확인 필요`로 기록합니다.

## 4. 제안 폴더 구조

```text
llm-wiki/
├── .agents/skills/
│   ├── baseline-spec-extractor/SKILL.md
│   └── pr-spec-extractor/SKILL.md
├── raw/<domain>/<module>/
│   ├── baseline-spec.md
│   └── changes/<YYYY>/<PR-or-change-id>.md
├── knowledge/<domain>/
│   ├── index.md
│   ├── policy.md
│   ├── data-model.md
│   └── workflow.md
├── semantic-analysis/
│   ├── identifiers.json
│   └── relationships.json
├── workflows/
│   ├── knowledge-ingest/SKILL.md
│   └── knowledge-lint/SKILL.md
├── scripts/                 # 링크·메타데이터·식별자 검사와 사이트 생성 보조
├── site/                    # 정적 사이트 생성 결과
├── AGENTS.md
├── mkdocs.yml
└── README.md
```

`<domain>`, `<module>`은 대상 저장소를 조사한 뒤 실제 용어로 정합니다. PR 스펙과 기준선을 별도 파일로 두어 변경 출처와 시점을 추적합니다. 이 제안 구조는 실제 코드 경계를 확인한 뒤 조정합니다.

## 5. Markdown 문서 형식과 예시

### Raw 기준선 스펙 예시

```markdown
---
title: 주문 생성 모듈 기준선 스펙
doc_type: raw_baseline
domain: order
module: order-creation
status: review_required
source_revision: "<git commit SHA>"
extracted_at: "<연-월-일>"
sources:
  - path: src/orders/create_order.py
    symbol: CreateOrder.execute
    lines: "<start>-<end>"
  - path: config/order.yaml
    symbol: order.max_items
    lines: "<start>-<end>"
---

# 주문 생성 모듈 기준선 스펙

## 동작 기준

### 주문 품목 수
- 규칙: 요청 품목 수는 설정 `order.max_items` 이하여야 한다.
- 실패 동작: 초과하면 `OrderLimitExceeded`가 발생한다.
- 근거: `src/orders/create_order.py`, `CreateOrder.execute`, `<lines>`;
  `config/order.yaml`, `order.max_items`, `<lines>`.
- 확실성: 확인됨

## 처리 흐름
1. 요청 검증 후 주문 데이터를 생성한다.
2. 검증 실패 시 저장 단계로 진행하지 않는다.
- 근거: `src/orders/create_order.py`, `CreateOrder.execute`, `<lines>`.

## 외부 식별자
- 예시 식별자: `order.created.v1` (실제 코드에서 확인한 원문을 그대로 기록)
- 유형 및 방향: 코드에서 확인한 발행/구독 방향만 기록
- 근거: `<path>` `<symbol>` `<lines>`

## 확인 필요
- 설정값이 환경별로 달라지는 경우, 각 환경에서 실제 적용되는 값을 확인해야 한다.
- 정책의 사업상 결정 배경은 코드 근거만으로 확인할 수 없다.

## 분석 범위와 제외 항목
- 분석한 경로와 revision: 위 메타데이터 참조
- 제외한 경로와 사유: `<없으면 없음>`
```

위 내용은 문서 형식 예시이며 실제 주문 도메인 사실을 주장하지 않습니다. 실제 문서를 만들 때는 자리표시자를 모두 바꾸고 코드 위치를 확인합니다.

### 지식 문서 예시

```markdown
---
title: 주문 정책
doc_type: knowledge_policy
domain: order
tags: [주문, 정책]
sources:
  - ../../raw/order/order-creation/baseline-spec.md#동작-스펙
last_updated: "<YYYY-MM-DD>"
---

# 주문 정책

> 한 줄 요약: 주문 생성에 적용되는 검증 정책과 실패 조건을 설명합니다.

## 품목 수 제한

요청 품목 수는 `order.max_items` 설정값 이하여야 한다. 초과 요청은
`OrderLimitExceeded`로 거부되며 저장 단계로 진행하지 않는다.

- 근거: [주문 생성 baseline](../../raw/order/order-creation/baseline-spec.md)
- 적용 범위: 코드와 설정에서 확인한 내용만 기록
- 확인 필요: 환경별 설정값과 정책 결정 배경은 담당자 확인 전까지 미확정

## 함께 읽을 문서
- [주문 데이터 모델](data-model.md)
- [주문 생성 흐름](workflow.md)
```

### 변경 기록 예시

`raw/<domain>/<module>/changes/<YYYY>/<change-id>.md`에는 변경 유형(ADD/UPDATE/DELETE), 변경 전후 동작, 근거 revision과 파일 위치, 영향받는 knowledge 문서, 미해결 질문을 기록합니다. 지식 문서는 현재 상태로 갱신하되 이전 변경 기록은 보존합니다.

## 6. 기준선 스펙 추출 Skill 설계

### 입력

- 대상 Git 저장소 경로와 현재 commit SHA/브랜치
- 저장소의 소스 코드, 설정, 기존 문서, 주석
- 분석 대상/제외 경로 또는 저장소 전체 기본 범위
- 저장소 언어·빌드 구조를 확인하는 데 필요한 README 및 설정

분석 범위와 commit SHA를 결과에 기록합니다. 큰 저장소는 도메인/모듈 단위로 나눠 분석하고 관련 정의를 따라가며 확인합니다. 우선순위 규칙이나 사업 배경은 제공된 자료로 확인될 때만 기록합니다.

### 분석 절차

1. 저장소 지침과 디렉터리 구조를 읽고 도메인·모듈 후보, 언어, 설정 진입점을 파악한다.
2. DTO/Entity, validator, 서비스/use case, 예외, 설정, 외부 API·이벤트·DB 경계, 관련 테스트와 문서를 찾아 교차 확인한다.
3. 클래스 목록이 아니라 정책, 데이터 제약, 처리 순서·분기, 예외, 입출력 및 모듈 관계로 사실을 정리한다.
4. 모든 사실에 경로, 심볼, 가능한 경우 줄 범위와 revision을 연결한다. 설정 기본값과 환경별 override 등 서로 다른 근거도 구분한다.
5. 원문 식별자(API 경로, topic, 컬렉션, enum, 오류 코드, 설정 키)는 코드 표기를 그대로 유지하고 출처와 대조한다.
6. 상충하는 코드/설정/문서, 런타임 값, 모호한 의도는 선택적으로 단정하지 않고 충돌 또는 확인 질문으로 남긴다.
7. 자기 검토: 근거 없는 문장, 설명만 있고 정책 의미가 없는 목록, 식별자 변형, 빠진 예외, 누락된 연동을 점검한다.
8. 검토용 Markdown 초안과 확인 질문을 작성합니다. 승인 전 상태는 `review_required`로 둡니다.

### 산출물

- 모듈별 `baseline-spec.md` 초안
- 필요 시 도메인/모듈 분할 제안과 분석 범위 기록
- 미확정 질문 목록
- 코드 근거가 추적 가능한 각 사실 및 확인된 식별자

최초 기준선은 코드 분석만으로 확정하지 않습니다. 담당자의 답변과 검토가 필요한 규칙을 반영한 뒤 승인합니다. 정정 시 기존 기준선의 근거와 이력을 보존하는 방법(새 revision 파일 또는 명시적인 대체 관계)을 실제 저장소에 적용할 때 정합니다.

## 7. `baseline-spec-extractor/SKILL.md` 구성

```markdown
---
name: baseline-spec-extractor
description: 저장소 코드와 설정에서 근거를 추적할 수 있는 현재 동작 기준선을 작성한다.
---

# 기준선 스펙 추출기

## 목표와 사용 시점
저장소 전체 또는 지정한 도메인/모듈의 첫 기준선을 만들 때 사용한다.

## 필수 원칙
- 코드와 설정으로 확인되는 동작을 우선 기록한다.
- 근거가 없는 정책이나 의도를 추측하지 않는다.
- 업무 의미 중심으로 쓰고 구조 목록을 만들지 않는다.
- 외부 식별자와 enum/설정 키는 원문 그대로 쓴다.
- 모호함, 상충, 미확인 배경은 확인 필요로 남긴다.
- 기존 raw 파일을 덮어쓰지 않는다.

## 작업 절차
1. AGENTS.md와 분석 범위를 확인한다.
2. 도메인과 모듈을 정하고 핵심 진입점과 관련 코드를 조사한다.
3. 데이터, 정책, 처리 흐름, 예외, 설정, 연동, 결정 배경을 확인한다.
4. 각 사실을 파일/심볼/줄/commit에 연결한다.
5. 참고 문서의 메타데이터와 항목 구성을 따라 초안을 작성한다.
6. 자체 검토 후 미확정 사항과 사람 확인 질문을 보고한다.

## 출력 및 완료 조건
`raw/<domain>/<module>/baseline-spec.md` 초안과 질문 목록을 만든다.
모든 정책 문장에 근거가 있고, 원문 식별자가 검증되며, 미확정 항목이 표시되어야 완료입니다.

## 참고 문서
- references/raw-spec-format.md
- references/evidence-and-confidence.md
```

Skill은 의미 분석을 LLM에 맡깁니다. 보조 스크립트는 파일 목록, git revision, 코드 위치 수집처럼 반복 가능한 일만 맡고, 정규식/AST 결과를 정책 판단으로 간주하지 않습니다.

## 8. 문서 검사와 근거 추적 기준

자동 검사 스크립트는 필수 문서 정보, 링크 대상, 문서 인덱스, 코드 식별자 표기가 원문과 다를 가능성, 기준선 이후 raw 변경의 knowledge 반영 여부, Markdown/사이트 생성 오류를 검사합니다. 정책 간 의미 충돌이나 raw 변경이 knowledge에 미치는 영향은 LLM 검토 대상으로 표시하고, 근거 문서와 함께 보고합니다. 문서 검사는 raw를 수정하지 않습니다. 문제는 해당 변경을 반영한 새 기록을 추가하거나 knowledge를 다시 정리해 해결합니다.

## 9. 기술 스택 제안

| 용도 | 제안 | 이유 |
|---|---|---|
| 용도 | 제안 기술 | 선택 이유 |
|---|---|---|
| 원본/버전 관리 | 로컬 Git + Markdown | 별도 인프라 없이 변경 이력과 검토 기록 관리 |
| 의미 분석 | Codex Skills (`SKILL.md`) | 코드 맥락과 도메인 의미 분석 |
| 반복 작업 보조 | Python 3 표준 라이브러리 우선 | git 정보, 파일·링크·문서 정보 검사 등을 재현 가능하게 수행 |
| 웹 사이트 | MkDocs Material + `scripts/build_site.py` | 원본 Markdown을 임시 문서 폴더로 모아 정적 HTML 생성. 중복 문서 없이 탐색과 링크 제공 |
| 사이트 검색 | 우선 MkDocs의 내장 정적 검색 | 검색 서버나 데이터베이스 없이 배포 가능 |
| 자동 실행 | GitHub Actions는 후속 단계 | 로컬에서 설계와 문서를 정리한 뒤 PR/주기 실행 연결 |
| 검색 확장 | JSON/Markdown 관계 색인 우선 | 식별자와 별칭 연결의 필요성을 확인한 뒤 확장 |

사이트는 Markdown 원본에서 생성합니다. 원본과 웹에서 편집하는 사본을 따로 관리하지 않습니다. Python 패키지는 꼭 필요한 것만 사용하고, 버전을 고정해 로컬에서도 같은 결과를 만들 수 있게 안내합니다.

## 10. 구현 순서 제안

1. 설계를 검토하고 분석할 저장소 선택
2. 문서 정보 규약, `AGENTS.md`, 기준선 추출 Skill 마련
3. 실제 저장소의 작은 도메인을 분석하고 검토 의견 반영
4. knowledge 통합과 링크/문서 정보 검사 구현
5. 정적 Wiki 생성
6. PR 변경 추출, 의미 색인, 자동 실행 확장

각 단계에서는 변경 파일, 실행 방법, 검토 결과를 설명합니다. 현재 저장소에는 대상 도메인 코드가 없으므로 공통 폴더와 문서 도구를 구성했으며, 실제 기준선은 분석할 저장소가 정해진 뒤 작성해야 합니다.

## 11. 이후 결정할 항목

- 최초 기준선을 만들 대상 저장소와 도메인/모듈
- 승인 후 raw 기준선을 수정 금지로 할지, 정정 시 새 revision 문서를 만들지
- 줄 번호가 바뀌어도 코드 근거를 찾을 수 있는 방식(commit SHA + 심볼 + 줄 범위 등)
- 문서 앞부분 정보 필드와 날짜 형식, Markdown 확장 문법의 범위
- 초기 사이트 공개 범위와 배포 방식
- PR 리뷰 의견/ADR 등 코드 외 맥락을 raw 근거로 수집할 범위
