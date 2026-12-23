---
title: Inventory API baseline 검토 결과
doc_type: review_report
subject: raw/inventory/inventory-api/baseline-spec.md
source_revision: 9291659de0610105fba924618ed43be5c8e67b23
reviewed_at: 2026-12-20
---

# Inventory API baseline 검토 결과

## 검토 범위

대상 저장소 `python-inventory-api`의 HEAD `9291659de0610105fba924618ed43be5c8e67b23`에서 baseline의 정책·동작 주장과 연결된 코드, 설정, 테스트를 대조했습니다. 저장소 HEAD는 baseline의 `source_revision`과 같습니다. raw 원본은 변경하지 않았습니다. 테스트 실행은 하지 않았고, 테스트 코드는 동작 사례를 확인하는 근거로만 사용했습니다.

표시 의미:

- **확인**: 대상 코드/설정과 직접 일치
- **수정 필요**: 주장 자체 또는 근거 범위를 코드에 맞게 고쳐야 함
- **미확정**: 저장소 자료만으로 결정할 수 없음

## 사실별 대조

### 경계와 도메인

| 상태 | 주장 | 대조 결과 및 근거 |
|---|---|---|
| 확인 | `inventory` 도메인에서 `inventory-api` 모듈을 제안 | `Item`, `/items` CRUD 및 재고 조정이 단일 API 모듈에 모여 있습니다. 근거: `app/models.py:6-19`, `app/routers/items.py:11-107`, `app/main.py:6-24`. 이는 코드 응집도에 따른 분류 제안입니다. |
| 확인 | 모듈을 하나의 분석 단위로 묶음 | 정정 후 문구는 하나의 FastAPI 앱에 라우팅/모델/설정이 연결된다는 범위로 한정합니다(`app/main.py:6-24`). 배포 단위 여부는 주장하지 않습니다. |

### 데이터와 입력 규칙

| 상태 | 주장 | 대조 결과 및 근거 |
|---|---|---|
| 확인 | `Item.id`는 nullable Python 타입의 기본 키이고 생성 후 응답에서 정수로 반환 | `app/models.py:13`, `app/schemas.py:51-54`, 생성 테스트 `tests/test_items.py:26-30`. |
| 확인 | SQLite에서 `sqlite_autoincrement=True`를 설정 | `app/models.py:9-11`. 이 설정이 다른 DB에도 동일하게 적용된다고 일반화하면 안 됩니다. |
| 확인 | `name` 및 `sku` 요청 값은 각각 1–100, 1–50자 | `app/schemas.py:9-10`; 빈 문자열과 경계 입력 검사는 `tests/test_items.py:56-70`. 모델 컬럼에는 `max_length`가 있고, 최소 길이 검사는 요청 스키마에서 수행됩니다(`app/models.py:14,17`). |
| 확인 | `sku` 컬럼에 unique 및 index 설정 | `app/models.py:17`; 중복 생성/수정 및 직접 DB 제약 테스트 `tests/test_items.py:167-212`. |
| 확인 (정정 완료) | `IntegrityError` 처리 범위 | baseline을 “모든 `IntegrityError`를 rollback하고 해당 409 메시지로 변환하며, 원인을 SKU 중복인지 구분하지 않음”으로 정정했습니다. 코드와 일치합니다(`app/routers/items.py:24-38`). |
| 확인 | `price`는 `Decimal`, 0 이상, 최대 10자리 및 소수점 2자리 제약을 스키마와 모델에 설정 | `app/schemas.py:11`, `app/models.py:18`; 음수와 소수점 초과 입력 테스트 `tests/test_items.py:56-70`. JSON 응답 문자열 사례 `tests/test_items.py:26-37`. |
| 확인 | `quantity`는 요청 스키마에서 0 이상 정수이며 ORM 필드에는 별도 제약이 없음 | `app/schemas.py:12,25`, `app/models.py:19`. 음수 생성 입력 테스트 `tests/test_items.py:56-70`. |
| 확인 | `ItemCreate`가 `ItemBase`를 상속하고, `ItemUpdate`는 선택 필드를 제공하며 명시적 `null`을 거부 | `app/schemas.py:15-16,19-34`; PATCH 테스트 `tests/test_items.py:131-161`. PATCH는 `exclude_unset=True`로 전달 필드만 적용(`app/routers/items.py:65-74`). |
| 확인 | `StockAdjustment.amount`는 0이 아닌 정수 | `app/schemas.py:37-48`; 테스트 `tests/test_items.py:246-302`에서 0 및 부적합 입력을 검사합니다. |

### API 동작 및 오류

| 상태 | 주장 | 대조 결과 및 근거 |
|---|---|---|
| 확인 | `GET /health`가 `{"status":"ok"}`를 반환 | `app/main.py:27-29`; `tests/test_items.py:16-20`. |
| 확인 | `POST /items`가 생성 후 `ItemRead`로 응답하고 상태 201 | `app/routers/items.py:41-47`; `tests/test_items.py:26-30`. |
| 확인 | 목록 기본값 `skip=0`, `limit=100`; limit 1–100; ID 오름차순 페이지 조회 | `app/routers/items.py:50-57`; pagination 테스트 `tests/test_items.py:76-106`. |
| 확인 | 없는 ID의 조회/수정/삭제 및 재고 조정은 404, detail은 `Item {item_id} not found` | 공통 helper `app/routers/items.py:14-21`, 각 라우트 60-62, 65-68, 77-82, 103-106행. 관련 테스트에서 404를 확인합니다. |
| 확인 | 재고 조정은 현재 수량과 `amount`를 더하고 결과가 음수면 409; 거부 시 저장하지 않음 | `app/routers/items.py:77-100`; 테스트 `tests/test_items.py:246-302`. 0 요청은 스키마에서 422 처리(`app/schemas.py:42-48`). |
| 확인 | 재고 조정은 read/check/write 사이 race 가능성이 코드 주석에 명시됨 | `app/routers/items.py:91-95`. 이는 동시 요청 시 실제 발생 여부를 재현 테스트한 결과가 아니라 코드가 명시한 한계입니다. |
| 확인 | 삭제 성공은 본문 없는 204 | `app/routers/items.py:103-107`; 테스트 `tests/test_items.py:218-240`. |
| 확인 | 라우터 prefix/tag 및 앱 이름/버전 | `app/routers/items.py:11-12`; `app/main.py:17-24`. |

### 설정, 흐름, 연동 및 문서 주장

| 상태 | 주장 | 대조 결과 및 근거 |
|---|---|---|
| 확인 | startup lifespan에서 `create_db_and_tables()`를 호출하고 SQLModel metadata로 테이블 생성 | `app/main.py:10-14`, `app/database.py:15-16`. |
| 확인 | `DATABASE_URL` 환경 변수를 읽고 기본값 `sqlite:///./inventory.db` 사용; `check_same_thread=False` 전달 | `app/database.py:8-12`. 실제 배포 환경의 변수 값은 확인되지 않습니다. |
| 확인 | 요청 세션은 dependency로 생성 | `app/database.py:19-25`; 테스트 override는 `tests/conftest.py:25-30`. |
| 확인 | 테스트 fixture는 `sqlite://`, `StaticPool`을 쓰고 테스트마다 schema를 생성 | `tests/conftest.py:10-22`. |
| 확인 | CI workflow에 Python 3.13, Ruff 검사/포맷 확인, pytest 단계가 선언됨 | `.github/workflows/ci.yml:1-31`. workflow 정의를 확인한 것이며 이번 검토에서 실행 결과를 확인한 것은 아닙니다. |
| 확인 | README의 문서화 주장 및 앱 코드 범위 | README가 SKU case-sensitive와 no authentication을 문서화하고 앱 코드에서 인증 구현을 찾을 수 없다는 사실로 한정했습니다(`README.md:185-186`, 앱 파일 전반). |
| 미확정 | SKU 대소문자 구분을 모든 지원 DB에서 보장하는지 | README의 문서화는 확인했지만 지원 DB 범위/요구 계약 근거가 없어 일반 정책 여부는 미확정으로 남깁니다. |
| 미확정 | 배포 환경에서 인증/인가를 앞단에서 제공하는지 | 저장소 앱 코드에 인증 구현이 없다는 점은 확인했습니다. 실제 노출 여부는 외부 배포 설정이 없어 알 수 없습니다. |
| 미확정 | 실제 환경의 `DATABASE_URL` 주입 값/수단 | 코드가 환경 변수와 기본값을 읽는 점은 확인했습니다(`app/database.py:8`). 외부 런처가 전달하는 값과 방법은 저장소에 없습니다. |
| 확인 | 분석 대상 HEAD 커밋은 README clone URL 예시를 바꾼 커밋이며 앱 동작 파일은 변경되지 않음 | HEAD SHA가 baseline과 일치하며 해당 커밋 변경은 README의 clone URL입니다. 동작 근거 자체는 위 코드에 있습니다. |

## 근거 메타데이터 정정 필요

baseline의 YAML `sources`에서 일부 `lines` 값은 대상 파일과 맞지 않거나 형식이 일정하지 않습니다. 정책 내용의 정확성과 별개로 재현 가능한 출처를 위해 고쳐야 합니다.

| 상태 | raw 메타데이터 | 코드 대조 |
|---|---|---|
| 확인 (정정 완료) | README의 줄 범위 | 실제 범위 `1-194`로 수정했습니다. |
| 확인 (정정 완료) | `.gitignore`의 줄 범위 | 실제 범위 `1-21`로 수정했습니다. |
| 확인 (정정 완료) | `pyproject.toml`의 줄 범위 | 실제 범위 `1-17`로 수정했습니다. |
| 확인 (정정 완료) | baseline의 대표 코드 링크 | 코드 근거를 고정 commit GitHub permalink로 변경했습니다. 나머지 출처는 YAML의 저장소 기준 경로, 심볼 및 SHA로 추적 가능합니다. |

`requirements.txt`의 1–2행, `requirements-dev.txt`의 1–4행, `.github/workflows/ci.yml`의 1–31행 등 나머지 표기된 범위는 확인한 파일 길이와 일치합니다.

## 미확정 질문

1. SKU는 대소문자를 구분하는 것이 요구 계약인가요? SQLite 외 DB에서도 같은 동작을 보장해야 하나요?
2. 인증/인가를 제공하는 배포 proxy, gateway 또는 플랫폼 설정이 있나요? 있다면 어느 저장소/설정이 근거인가요?
3. 운영 DB의 migration과 재고 동시성 제어에 대해 합의된 운영 절차나 ADR이 있나요?
4. `DATABASE_URL`은 로컬·CI·운영에서 어디서 주입되고, 기본 SQLite 경로는 어떤 환경에서만 사용하나요?
5. README의 “38 automated tests”와 현재 test 함수/parameterized case 수를 대조할 최신 CI 결과 또는 수집 로그가 있나요? 이번 검토에서는 실행하지 않았으므로 결과 수를 확인하지 않았습니다.
6. 문서·코드 출처의 줄 번호가 revision마다 달라질 수 있는데, report와 raw에서 SHA가 붙은 경로/심볼만으로 충분한지, permalink도 관리할지 정해야 합니다.

## 요약

API 동작 및 데이터 제약의 대조는 확인됐고, 발견한 문구와 출처 범위 오류도 baseline에 정정했습니다. 배포 설정, SKU 정책의 DB 간 보장, 실제 인증 구성 및 환경별 설정 값은 저장소 코드만으로 확정할 수 없습니다.

## 후속 조치

baseline을 대조 결과에 맞게 정정했습니다.

- `commit_or_409`는 모든 `IntegrityError`를 동일한 409 SKU 메시지로 바꾼다고 범위를 명확히 했습니다. 이 동작은 코드로 **확인**했습니다.
- domain/module 설명에서 배포 단위라는 확인 불가 주장을 제거하고, 한 FastAPI 앱에 코드가 연결된다는 확인 가능한 설명으로 바꿨습니다.
- README, `pyproject.toml`, `.gitignore`의 `sources.lines`를 실제 파일 범위로 고쳤습니다. 코드 근거 링크는 대상 저장소의 고정 commit permalink로 연결했습니다.
- README가 SKU를 case-sensitive로 설명한다는 점과 분석 범위 내 앱 코드에 인증 구현이 없다는 점은 **확인**으로 표현을 한정했습니다.

다음은 여전히 **미확정**이며, 코드 문구 수정만으로 확인 처리할 수 없습니다.

1. SKU 대소문자 구분을 모든 지원 DB에서 보장해야 하는지 (요구 계약 및 DB 범위 필요)
2. 배포 앞단에서 인증/인가를 제공하는지 (배포 설정 또는 별도 저장소 필요)
3. 실제 환경에서 `DATABASE_URL`을 어떤 값과 수단으로 주입하는지 (환경별 설정 필요)
4. 테스트가 README의 38건 설명과 일치하는지 (수집/CI 결과 필요; 이 검토에서 테스트를 실행하지 않음)
5. 운영 migration 및 동시성 대응 절차 (운영 결정/ADR 필요)

이 항목들은 사실을 임의로 `확인`으로 바꾸지 않고, 필요한 근거가 제공되면 별도로 대조할 수 있도록 질문으로 남겼습니다. 최초 검토 당시 raw를 보존했고, 이번 후속 요청에 따라 위 정정 사항만 baseline에 반영했습니다.
