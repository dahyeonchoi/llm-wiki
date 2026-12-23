---
title: Inventory API 기준선 스펙
doc_type: raw_baseline
domain: inventory
module: inventory-api
status: approved
source_revision: 9291659de0610105fba924618ed43be5c8e67b23
extracted_at: 2026-12-20
scope:
  included:
    - app/
    - tests/
    - README.md
    - requirements.txt
    - requirements-dev.txt
    - pyproject.toml
    - .github/workflows/ci.yml
    - .gitignore
  excluded:
    - path: .git/
      reason: 저장소 객체와 전체 이력은 현재 revision의 동작 스펙 추출 범위가 아님
    - path: 로컬 .env 및 실행 환경
      reason: 로컬 값은 revision에 고정되지 않으며 저장소 코드에서 확인할 수 없음
    - path: 가상환경, 캐시, 생성된 *.db
      reason: 로컬 생성 산출물이며 기준 코드의 추적 파일이 아님
    - path: 외부 배포 인프라
      reason: 대상 저장소에 포함되지 않아 구성 및 동작을 검증할 수 없음
sources:
  - path: app/main.py
    symbol: lifespan, app, health_check
    lines: 10-29
  - path: app/database.py
    symbol: DATABASE_URL, engine, create_db_and_tables, get_session
    lines: 8-25
  - path: app/models.py
    symbol: Item
    lines: 6-19
  - path: app/schemas.py
    symbol: ItemBase, ItemCreate, ItemUpdate, StockAdjustment, ItemRead
    lines: 6-54
  - path: app/routers/items.py
    symbol: router, get_item_or_404, commit_or_409, CRUD routes, adjust_stock
    lines: 11-107
  - path: tests/conftest.py
    symbol: session fixture, dependency override
    lines: 10-29
  - path: tests/test_items.py
    symbol: health, CRUD, validation, SKU conflict, stock adjustment tests
    lines: 7-302
  - path: README.md
    symbol: setup, API usage, design notes, limitations
    lines: 1-194
  - path: requirements.txt
    symbol: runtime dependencies
    lines: 1-2
  - path: requirements-dev.txt
    symbol: development dependencies
    lines: 1-4
  - path: pyproject.toml
    symbol: pytest and Ruff configuration
    lines: 1-17
  - path: .github/workflows/ci.yml
    symbol: CI workflow
    lines: 1-31
  - path: .gitignore
    symbol: ignored local artifacts
    lines: 1-21
---

# Inventory API 기준선 스펙

> 검토 상태: `review_required`. 아래는 대상 저장소의 고정된 revision에서 확인한 동작 초안입니다. 승인된 도메인 지식으로 취급하기 전에 미확정 질문을 확인하세요.

## 저장소 및 경계 제안

- 도메인: `inventory` — 재고 품목, SKU, 가격 및 수량을 다루는 API.
- 모듈: `inventory-api` — HTTP 라우팅, 요청/응답 스키마, SQLModel 저장과 설정을 포함하는 분석 단위.
- 근거: 저장소 코드에서 이 경로들이 하나의 FastAPI 앱에 연결됩니다. 배포 단위 여부는 저장소에 배포 설정이 없어 여기서 주장하지 않습니다.

## 데이터 및 입력 규칙

### Item

| 필드 | 확인한 규칙 | 근거 |
|---|---|---|
| `id` | 정수 기본 키. 생성 요청에서 지정하지 않으며 응답에 포함됩니다. SQLite에서 자동 증가가 설정됩니다. | [`app/models.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/models.py#L9-L13) `Item.id`; [`app/schemas.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/schemas.py#L51-L54) `ItemRead` |
| `name` | 문자열, 길이 1–100. | `app/models.py` `Item.name`, 14행; `app/schemas.py` `ItemBase.name`, 6–8행 |
| `sku` | 문자열, 길이 1–50. DB 컬럼은 unique 및 index 설정입니다. | `app/models.py` `Item.sku`, 17행; `app/schemas.py` `ItemBase.sku`, 9–10행 |
| `price` | Decimal, 0 이상, 최대 10자리 및 소수점 이하 2자리로 검증합니다. 응답 JSON에서는 문자열 표현이 테스트됩니다. | `app/models.py` `Item.price`, 18행; `app/schemas.py` `ItemBase.price`, 11행; `tests/test_items.py` 가격 테스트, 26–70행 |
| `quantity` | 요청 스키마에서는 0 이상 정수입니다. ORM 필드 자체에는 별도 음수 제한이 확인되지 않았습니다. | `app/models.py` `Item.quantity`, 19행; `app/schemas.py` `ItemBase.quantity`, 12행 |

`ItemCreate`는 `ItemBase`를 상속합니다. `ItemUpdate` 필드는 선택 사항이며, 제공된 필드만 반영합니다. 명시적 `null`은 필드별 validator에서 거부됩니다. `StockAdjustment.amount`는 0이 아닌 정수입니다. [근거: `app/schemas.py` `ItemCreate` 15–16행, `ItemUpdate` 19–34행, `StockAdjustment` 37–48행; PATCH 테스트 `tests/test_items.py` 131–161행]

## HTTP 동작과 정책

| 동작 | 현재 코드에서 확인한 동작 | 근거 |
|---|---|---|
| 상태 확인 | `GET /health`는 `{"status":"ok"}`를 반환합니다. | [`app/main.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/main.py) `health_check`, 27–29행 |
| 품목 생성 | `POST /items`는 `ItemCreate`를 받아 행을 저장하고 `ItemRead`를 반환합니다. 성공 상태는 201입니다. | [`app/routers/items.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/routers/items.py#L41-L47) `create_item` |
| 목록 | `GET /items`는 `skip` 기본값 0, `limit` 기본값 100(1–100)을 받아 ID 오름차순으로 페이지 조회합니다. | `items.py` `list_items`, 50–57행; pagination 테스트 `tests/test_items.py` 76–106행 |
| 단건 조회 | `GET /items/{item_id}`에서 항목이 없으면 404와 `Item {item_id} not found`를 반환합니다. | `items.py` `get_item_or_404`, 14–21행 및 조회 라우트 60–62행 |
| 부분 수정 | `PATCH /items/{item_id}`는 전달된 필드만 적용합니다. 없는 ID는 404입니다. | `items.py` `update_item`, 65–74행; PATCH 테스트 131–161행 |
| 재고 조정 | `POST /items/{item_id}/adjust-stock`는 현재 수량에 요청량을 더합니다. 결과가 음수이면 409 `Insufficient stock: quantity is ..., cannot remove ...`이며 수량은 바뀌지 않습니다. | `items.py` `adjust_stock`, 77–100행; 테스트 246–302행 |
| 삭제 | `DELETE /items/{item_id}`는 삭제 후 본문 없는 204를 반환합니다. | `items.py` `delete_item`, 103–107행; 테스트 218–240행 |
| 무결성 오류 | commit에서 발생한 모든 `IntegrityError`를 rollback하고 409 `Item with SKU '<sku>' already exists`로 변환합니다. 구현은 예외 원인이 실제 SKU 중복인지 판별하지 않습니다. 중복 SKU는 테스트된 대표 사례입니다. | `items.py` `commit_or_409`, 24–38행; 테스트 167–212행 |

라우터 prefix는 `/items`이고 tag는 `items`입니다. 앱은 `Inventory API`, 버전 `0.1.0`으로 설정됩니다. [근거: `app/routers/items.py` 11–12행; `app/main.py` 17–24행]

코드 주석은 동시 재고 조정에서 읽기/검사/쓰기 사이 race 가능성을 명시합니다. 데이터베이스 수준의 원자적 조건 갱신은 이 경로에서 확인되지 않았습니다. [근거: `app/routers/items.py` `adjust_stock`, 87–95행]

## 처리 흐름 및 저장소 설정

1. 앱 startup lifespan에서 `create_db_and_tables()`를 호출합니다.
2. SQLModel metadata로 테이블을 생성합니다.
3. 라우트가 dependency로 세션을 받아 요청을 처리하고 commit/refresh합니다.

[근거: [`app/main.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/main.py) lifespan 10–24행; [`app/database.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/database.py) `create_db_and_tables` 15–16행 및 `get_session` 19–25행; 라우트 `app/routers/items.py`]

`DATABASE_URL` 환경 변수를 사용하며 기본값은 `sqlite:///./inventory.db`입니다. 엔진에는 `check_same_thread=False`가 설정됩니다. [근거: `app/database.py` 8–12행]

CI workflow는 push to `main` 및 pull request에서 Python 3.13을 설정하고 Ruff lint/format 검사와 pytest를 수행하도록 정의되어 있습니다. 이는 workflow 설정의 확인이며 이번 분석에서 실제 CI나 테스트 실행을 뜻하지 않습니다. [근거: [`.github/workflows/ci.yml`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/.github/workflows/ci.yml), 1–31행]

테스트 fixture는 in-memory SQLite 및 `StaticPool`을 쓰고 앱 DB dependency를 fixture session으로 교체합니다. [근거: [`tests/conftest.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/tests/conftest.py), 10–29행]

## 외부 연동 및 의존성

분석 범위에서 외부 API, 메시지 broker, 이벤트 발행 연동은 확인되지 않았습니다. 저장소 요구사항에는 FastAPI와 SQLModel이 명시되어 있습니다. [근거: [`requirements.txt`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/requirements.txt); `app/` 및 `.github/workflows/ci.yml`]

식별자: API 경로 `/health`, `/items`, `/items/{item_id}`, `/items/{item_id}/adjust-stock`; 환경 변수 `DATABASE_URL`; DB 파일 기본값 `inventory.db`.

## 문서에 기록된 결정 및 제한

저장소 README는 SQLite 사용, migration 미구현, SKU 대소문자 구분, 동시 재고 조정 race, 인증 미구현을 명시합니다. 코드에는 migration 도구와 앱 내부 인증 구현이 없고, 재고 race는 코드 주석에도 명시되어 있습니다. 확인 가능한 범위는 “README에 case-sensitive라고 문서화됨”, “앱 코드에서 인증 구현이 확인되지 않음”까지입니다. 모든 지원 DB에서 SKU 비교가 같은지와 배포 앞단 인증 여부는 저장소 밖 정보가 없어 미확정입니다. [근거: [`README.md`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/README.md#L177-L186); [`app/routers/items.py`](https://github.com/Daashk/python-inventory-api/blob/9291659de0610105fba924618ed43be5c8e67b23/app/routers/items.py#L91-L95)]

## 확인이 필요한 질문

1. SKU 비교의 대소문자 구분은 모든 지원 DB에서 보장하려는 계약인가요? 코드에는 정규화가 없지만 테스트에서 대소문자 경계를 확인하지 못했습니다.
2. 배포 환경에서 인증/인가를 API 앞단에서 제공하나요? 저장소 코드에는 인증이 보이지 않습니다.
3. 운영 DB migration과 동시 재고 변경 제어를 어떤 절차로 보완할 계획인가요? 현재 앱 startup은 `create_all`을 호출하며 race 가능성이 주석에 기록되어 있습니다.
4. README가 말하는 테스트 수와 현재 수집 가능한 테스트 수를 확인할 CI 결과가 있나요? 이 추출에서는 테스트를 실행하지 않았습니다.
5. `DATABASE_URL`은 서비스 실행 환경에서 어떤 방식으로 주입되나요? `.env` 자동 로딩은 코드에서 확인되지 않았습니다.

## 분석 범위와 제외

포함: 애플리케이션 코드와 라우터, 모델 및 스키마, 테스트, README, dependency manifest, Ruff 설정, CI workflow, `.gitignore`.

제외: `.git/` 내부 객체 및 이력 전체, 로컬 가상환경/캐시, 실행 중 생성되는 `*.db`, 로컬 `.env` 값, 외부 배포 인프라. 최신 커밋 `9291659de0610105fba924618ed43be5c8e67b23`은 README clone URL의 예시 username을 바꾼 변경이며 API 동작 변경은 확인되지 않았습니다.

## 출처

모든 경로는 대상 저장소 `python-inventory-api` 기준입니다. 추출 기준 revision: `9291659de0610105fba924618ed43be5c8e67b23`.

| 경로 | 심볼/설정 | 줄 |
|---|---|---:|
| `app/main.py` | lifespan, app metadata, `health_check` | 10–29 |
| `app/database.py` | `DATABASE_URL`, engine, table/session setup | 8–25 |
| `app/models.py` | `Item` | 6–19 |
| `app/schemas.py` | `ItemBase`, `ItemCreate`, `ItemUpdate`, `StockAdjustment`, `ItemRead` | 6–54 |
| `app/routers/items.py` | router, lookup, commit helper, CRUD, stock adjustment | 11–107 |
| `tests/conftest.py` | `session` fixture, dependency override | 10–29 |
| `tests/test_items.py` | route and validation tests | 7–302 |
| `README.md` | 실행 안내, endpoint, 제한/설계 설명 | 1–194 |
| `requirements.txt` | runtime dependencies | 1–2 |
| `requirements-dev.txt` | test/lint dependencies | 1–4 |
| `pyproject.toml` | pytest/Ruff config | 1–17 |
| `.github/workflows/ci.yml` | CI triggers and checks | 1–31 |
| `.gitignore` | local generated files | 1–21 |
