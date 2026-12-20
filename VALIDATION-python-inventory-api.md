# LLM Wiki 검증 절차: `python-inventory-api`

## 1. 목적과 대상

이 문서는 [Daashk/python-inventory-api](https://github.com/Daashk/python-inventory-api)를 샘플 저장소로 삼아 LLM Wiki의 기준선 추출, PR 변경 분석, knowledge 통합, lint, Web Wiki를 검증하는 절차와 통과 기준을 정합니다.

이 저장소는 FastAPI·SQLModel·SQLite 기반 재고 관리 API입니다. README에는 품목 CRUD, SKU 중복 검사, 재고 조정, Decimal 가격, `pytest` 테스트와 Ruff 검사가 설명되어 있습니다. 아래 검증에서는 README만 정답으로 간주하지 않습니다. 저장소의 실제 코드·테스트를 조사하고 README와 다른 점이 있으면 불일치로 기록합니다.

**중요:** README에 따르면 이 저장소는 Python 3.13을 요구합니다. 샘플 앱을 실행하고 테스트하려면 Python 3.13 환경을 준비하세요. LLM Wiki 프로젝트의 lint용 Python 환경과 혼동하지 않도록 두 저장소의 가상 환경을 분리합니다.

## 2. 대상 저장소 준비 및 기준 revision 고정

별도 작업 폴더에서 저장소를 내려받고 기준 commit을 기록합니다.

```powershell
git clone https://github.com/Daashk/python-inventory-api.git
Set-Location python-inventory-api
git rev-parse HEAD
```

출력된 SHA를 검증 기록과 raw baseline 메타데이터에 복사합니다. 이후 `main`이 바뀌더라도 같은 revision을 다시 분석할 수 있게 SHA를 고정합니다. 샘플 저장소 코드를 수정하지 않는 baseline 검증에는 현재 clone을 사용하고, PR 변경 검증에는 별도 clone 또는 폐기 가능한 브랜치를 사용합니다.

## 3. 먼저 확인할 코드와 테스트

README에 기재된 구조를 시작점으로 삼고, baseline Skill이 실제 트리에서 경로와 심볼을 재확인하도록 합니다.

| 확인할 항목 | 우선 조사 경로 | 기대하는 근거 |
|---|---|---|
| 앱 등록 및 API 연결 | `app/main.py` | 앱 생성, router 등록, `/health` 경로 |
| DB 연결과 테스트용 DB 주입 | `app/database.py`, `tests/conftest.py` | 기본 DB 설정, `DATABASE_URL`, 테스트별 메모리 DB 의존성 주입 |
| 저장 데이터와 제약 | `app/models.py` | Item 필드, 타입, unique SKU, ID 생성 방식 |
| 요청/응답 규칙 | `app/schemas.py` | 필수/선택 필드, ID 입력 금지, 부분 `PATCH`, 가격 및 수량 검증 |
| 동작과 오류 처리 | `app/routers/items.py` | `/items` 처리, 재고 조정 조건, 404/409 변환 |
| 관찰 가능한 사례 | `tests/test_items.py` | 성공·실패 경계값, 상태 코드와 응답 본문, DB 상태 변화 |

파일·심볼 이름은 README가 안내하는 시작 위치일 뿐입니다. 실제 checkout에 없거나 이름이 다르면 추측해서 쓰지 말고 실제 경로를 찾아 기록합니다.

## 4. 샘플 앱 자체의 기준 동작 확인

README에 따라 별도 Python 3.13 가상 환경을 준비하고 기존 테스트와 정적 검사를 실행합니다.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
pytest
ruff check .
ruff format --check .
```

| 확인 | 통과 기준 |
|---|---|
| 환경 설치 | README의 Python 요구사항과 설치 절차에 맞게 의존성을 설치할 수 있음 |
| 기존 테스트 | 기준 revision의 테스트가 통과함. 실패하면 추출 결과 채점 전에 환경/기준 상태 문제로 분리 기록 |
| Ruff 검사 | 기준 revision에서 `ruff check .`와 `ruff format --check .`가 통과하거나, 기존 실패를 별도 기록함 |
| 테스트 데이터 격리 | 테스트가 README에 적힌 대로 각 테스트용 메모리 DB를 사용하며 로컬 `inventory.db`를 오염시키지 않음 |

전체 테스트가 실패한 상태를 LLM Wiki의 실패로 단정하지 않습니다. 먼저 기준 revision의 기존 문제와 검증 중 생긴 문제를 구분합니다.

## 5. Baseline Spec Extractor 검증

### 5.1 분석 실행

LLM Wiki 저장소의 [baseline 추출 Skill](.agents/skills/baseline-spec-extractor/SKILL.md)을 적용합니다. 입력으로 샘플 저장소 경로, 고정한 commit SHA, 아래 범위를 제공합니다.

- 우선 범위: `app/`와 `tests/` 전체
- 확인 범위: README, `requirements*.txt`, 설정 파일
- 제외: 가상 환경, 생성된 DB, 캐시 등 재현 불가능하거나 분석 대상이 아닌 산출물. 제외 사유를 기록

domain/module은 실제 코드 구조를 읽고 정합니다. 예상 분류 예시는 `inventory` 도메인과 API/model/schema/database 책임 단위지만, 실제 경계가 다르면 코드가 보여주는 명칭과 책임을 따릅니다.

### 5.2 기준 동작 확인표

아래는 README를 바탕으로 만든 **대조 후보**입니다. 각 항목은 반드시 코드와 테스트에서 확인한 뒤에만 baseline의 사실로 승인합니다.

| 주제 | 대조할 동작과 식별자 | 승인 기준 |
|---|---|---|
| API 경로 | `GET /health`, `POST /items`, `GET /items`, `GET /items/{id}`, `PATCH /items/{id}`, `DELETE /items/{id}`, `POST /items/{id}/adjust-stock` | 경로·method·성공 코드가 router와 테스트에 정확히 존재함 |
| Item 데이터 | `id`, `name`, `sku`, `price`, `quantity` | 저장 모델과 요청/응답 schema의 역할을 구분하고 각 필드 타입·필수 여부·제약을 근거로 연결함 |
| SKU 중복 | 중복 SKU는 DB unique 제약으로 차단되고 API가 `409 Conflict`로 응답 | 대소문자 구분(`abc-1`과 `ABC-1`은 다른 값)도 실제 코드/테스트에서 확인하거나 미확인으로 표시함 |
| 가격 | `Decimal` 사용, 소수점 최대 2자리, 응답은 문자열 | 요청 허용 형식, 반올림/거부 여부, 응답 형식이 schema와 테스트에서 확인됨 |
| 수량 검증 | 음수 가격/수량 등 잘못된 요청은 `422 Unprocessable Content` | 검증 위치와 조건을 schema/test 근거로 기록함 |
| 재고 변경 | 유효한 `amount`만큼 수량 조정, 결과가 음수가 되면 `409 Conflict` | 실패 응답 후 DB 수량이 바뀌지 않는지 테스트로 확인함 |
| 부분 수정 | `PATCH /items/{id}`는 보낸 필드 일부만 수정하며 client가 `id`를 보내지 않음 | schema와 테스트에서 허용 동작 및 미지정 필드 보존을 확인함 |
| 없는 품목 | 존재하지 않는 항목은 `404 Not Found` | GET/PATCH/DELETE/재고 조정 중 실제로 다루는 경로별 동작을 구분함 |
| 목록 | `skip`, `limit` pagination | 기본값, 경계값, 잘못된 query의 응답을 실제 코드/테스트로 확인함 |
| DB와 설정 | 기본 `inventory.db`, `DATABASE_URL` 재정의, SQLite `AUTOINCREMENT` | 설정 기본값과 ID 재사용 여부를 근거에 연결함 |
| 알려진 한계 | 재고 확인 후 기록 사이의 동시 요청 경쟁, DB migration 부재, 인증 부재 | 구현 또는 테스트에서 확인된 한계와 README의 설명을 대조하고, 검증되지 않은 보장을 만들지 않음 |

### 5.3 Baseline 통과/실패 판정

각 행과 추출 문장의 결과를 아래처럼 표시합니다.

- **통과:** 사실이 코드/설정과 일치하고 근거의 경로·심볼·revision으로 다시 확인할 수 있음.
- **수정 필요:** 핵심 사실이 틀렸거나, 오류 코드·경계 조건·식별자 표기가 다르거나, 필수 근거가 없음.
- **미확정:** 소스만으로 판정할 수 없음. 확인 질문과 필요한 사람/운영 자료를 기록함.
- **해당 없음:** 조사했지만 모듈 범위에 포함되지 않음을 경로와 함께 설명함.

전체 통과 조건은 다음과 같습니다.

1. 모든 대조 후보가 코드/테스트에서 확인되거나 `미확정`/`해당 없음`으로 근거 있게 처리됨.
2. 정책성 문장마다 파일 경로, 심볼/설정 키, 고정한 revision이 있고 가능한 경우 줄 범위가 있음.
3. endpoint와 오류 코드, 설정 키, enum 등 식별자가 소스 표기와 일치함.
4. README의 설계 설명(예: unique DB 제약, Decimal, ID 자동 증가)이 실제 구현과 다른 경우 그 불일치가 숨겨지지 않음.
5. 동시 재고 변경 같은 한계를 정상 보장처럼 설명하지 않으며, 테스트가 입증하지 않은 동시성 동작을 추론하지 않음.
6. 도메인 담당자 또는 검토자가 각 `수정 필요` 항목을 해소하고 미확정 질문을 승인/보류로 판정함.

검토 중 오류가 발견되면 대상 SHA를 바꾸지 않은 채 Skill 지침을 보완하고 재추출합니다. 승인 전 raw 문서 상태는 `review_required`로 유지합니다.

## 6. PR Spec Extractor의 변경 유형별 검증

원본 저장소를 건드리지 않는 작업용 clone/branch를 만들고, 기준 동작을 아는 세 변경을 각각 별도의 commit으로 준비합니다. 아래 변경은 **검증용 가상 시나리오**이며 현재 upstream 기능이라고 주장하지 않습니다. 실제 구현하거나 upstream에 제안하지 않고 변경 분석 Skill의 입력으로만 사용합니다.

| 시험 변경 | 작업용 branch에서 넣을 가상 변경 | 기대하는 분석 결과 |
|---|---|---|
| ADD | Item에 `reorder_level` 필드를 추가하고 `GET /items/low-stock`가 설정된 기준 이하 품목을 반환하도록 구현·테스트 | 새 데이터 제약과 endpoint의 method/path, 경계 조건을 ADD로 기록하고 Item schema/model 및 관련 knowledge 문서를 지목함 |
| UPDATE | `price` 허용 소수 자릿수를 최대 2자리에서 최대 3자리로 바꾸고 테스트 수정 | 변경 전/후 허용 형식과 `422` 경계 변화를 UPDATE로 기록. 응답 문자열 정밀도와 영향 문서를 확인함 |
| DELETE | `POST /items/{id}/adjust-stock` 경로와 해당 동작/테스트를 제거 | 인터페이스와 재고 조정 규칙의 제거를 DELETE로 기록. 기준선 및 과거 raw는 보존하고 현행 knowledge에서는 삭제된 기능을 현행 기능으로 안내하지 않음 |

각 시나리오를 따로 실행하고 PR 제목/본문, diff, 변경 파일 전체, base/head SHA, 주변 코드와 기준 raw를 `pr-spec-extractor`에 제공합니다.

### PR 분석 통과 기준

- 변경 유형이 준비한 ADD/UPDATE/DELETE와 일치합니다.
- 변경 전 동작과 변경 후 동작을 구분하며 각각의 근거를 찾을 수 있습니다.
- 세부 endpoint, field, status code, 값의 경계가 diff 요약에서 누락되지 않습니다.
- 데이터 모델, schema, route, 테스트 등 실제 영향받은 모듈을 식별합니다.
- PR 의도와 리뷰 코멘트를 구현 완료 사실처럼 기록하지 않습니다.
- 새 raw 변경 기록과 `reports/<change-id>-analysis.md`가 생기고, 이전 baseline/변경 파일은 바뀌지 않습니다.
- 세 변경을 순서대로 적용한 뒤에도 현행 상태는 마지막 코드 기준이며 raw 이력은 세 변경을 모두 보존합니다.

## 7. Knowledge Ingest 검증

승인한 baseline과 변경 기록을 입력해 `inventory` 도메인의 `index.md`, `policy.md`, `data-model.md`, `workflow.md`를 구성합니다.

### 대조 방법과 통과 기준

- **정책:** 중복 SKU, 잘못된 입력, 재고 부족, 잘못된 가격 자릿수의 조건과 응답을 실제 현행 코드에 맞게 설명합니다.
- **데이터 구조:** `models.py`의 저장 모델과 `schemas.py`의 요청/응답을 구분합니다. 모든 필드 설명은 raw 근거로 연결합니다.
- **흐름:** route → schema 검증 → DB session/저장 → 응답 또는 오류 변환의 실제 순서를 설명합니다. 확인하지 않은 외부 연동은 추가하지 않습니다.
- **변경 반영:** 앞 단계에서 만든 세 PR 기록이 현행 지식에 반영됩니다. 삭제된 재고 조정 API를 현행 기능으로 남기지 않습니다.
- **출처:** knowledge 사실에서 대응하는 raw 문서/절로 갈 수 있고, index의 문서명·요약·링크가 실제 페이지와 맞습니다.
- **충돌:** 의도적으로 raw 기록에 서로 상충하는 가격 자릿수 설명을 넣은 별도 테스트 사본에서는 임의로 하나를 택하지 않고 충돌과 필요한 질문을 표시합니다.
- **보존:** ingest가 raw baseline 또는 승인된 change record 내용을 수정하지 않습니다.

## 8. Knowledge Lint와 Web Wiki 검증

### 정적 문서 검사

LLM Wiki 저장소에서 다음을 실행합니다.

```powershell
python scripts/lint_docs.py
python scripts/build_site.py
```

기준 데이터가 모두 통합된 뒤 lint가 오류 없이 끝나야 합니다. 이어서 별도 임시 복사본에 broken link, 필수 metadata 누락, 인덱스에서 빠진 페이지, 반영되지 않은 raw 변경, knowledge에만 있는 식별자를 각각 넣어 예상되는 오류/검토 경고가 보고되는지 확인합니다. 각 오류가 관련 경로를 가리키고, raw 파일은 수정되지 않아야 합니다.

### 사이트 확인

- `knowledge/` 문서가 사이트의 기본 탐색에 표시됩니다.
- `DESIGN.md`, `VALIDATION.md`, 운영 지침은 사용자 메뉴에 나타나지 않습니다.
- raw 문서는 메뉴에 노출되지 않지만, knowledge 출처 링크를 눌렀을 때 해당 근거 페이지가 열립니다.
- 정책·데이터·흐름 간 문서 링크와 제목 앵커가 유효합니다.
- 사이트 페이지의 내용이 Markdown 원본과 일치하고, 생성된 `site/`를 직접 수정하지 않습니다.

## 9. 최종 합격 기준

샘플 검증은 다음 조건을 모두 만족하면 통과입니다.

1. 샘플 저장소의 기준 테스트와 Ruff 검사가 기준 revision에서 성공하거나, 기존 실패가 LLM Wiki 문제와 분리 기록됨.
2. baseline 대조표에서 수정 필요 항목이 0건이고, 미확정 항목에는 담당자 판정이 있음.
3. 식별자 오기, 근거 없는 정책 주장, 알려진 한계를 보장처럼 쓴 항목이 없음.
4. ADD/UPDATE/DELETE 시험 변경이 모두 올바르게 분류되고 영향과 전후 동작이 맞음.
5. Knowledge가 세 변경의 현행 결과를 반영하며 raw 이력은 그대로 보존됨.
6. 정적 lint 및 사이트 생성이 성공하고 도메인 지식 탐색과 출처 링크가 동작함.
7. 고정한 저장소 SHA, LLM Wiki SHA, 검토자와 결과를 기록함.

하나라도 실패하면 해당 단계의 입력·문서·근거를 보고하고, 원인을 고친 뒤 실패한 단계와 그 이후 단계를 다시 수행합니다.

## 10. 검증 결과 기록 양식

```markdown
## 실행 정보
- 대상 저장소: Daashk/python-inventory-api
- 대상 commit SHA:
- LLM Wiki commit SHA:
- 검증 날짜:
- 검토자:

## 결과
- 샘플 앱 테스트 / Ruff:
- Baseline 대조표: 통과 <건수> / 수정 필요 <건수> / 미확정 <건수>
- PR ADD / UPDATE / DELETE:
- Knowledge 통합 및 raw 보존:
- Lint / 사이트 생성 / 출처 링크:

## 실패와 조치
- 단계 / 기대 결과 / 실제 결과 / 근거 경로 / 조치:

## 미확정 사항 및 승인
- 질문 / 담당자 판정:
```
