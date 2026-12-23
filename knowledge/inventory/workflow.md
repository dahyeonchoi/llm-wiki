---
title: Inventory 처리 흐름
doc_type: knowledge_workflow
domain: inventory
tags: [inventory, workflow]
last_updated: 2026-12-20
sources: ../../raw/inventory/inventory-api/baseline-spec.md
---

# Inventory 처리 흐름

> 요약: 하나의 FastAPI 앱이 startup 시 테이블을 준비하고, 요청별 세션으로 품목 CRUD 및 재고 조정을 처리합니다.

## 앱 시작 및 세션

1. 앱 lifespan이 시작될 때 `create_db_and_tables()`를 호출합니다.
2. `SQLModel.metadata.create_all(engine)`이 현재 metadata에 맞춰 테이블을 생성합니다.
3. 라우트는 `SessionDep`를 통해 세션을 받고 DB 작업 후 commit/refresh합니다.

`DATABASE_URL` 환경 변수 기본값은 `sqlite:///./inventory.db`이며, engine 생성 시 `check_same_thread=False`를 전달합니다. 실제 배포 환경의 URL 주입 값은 이 저장소에서 확인되지 않습니다.

근거: [raw baseline — 처리 흐름 및 저장소 설정](../../raw/inventory/inventory-api/baseline-spec.md).

## 요청 흐름

| 호출자 / 입력 | 인터페이스 식별자 | 처리와 결과 | 근거 |
|---|---|---|---|
| 상태 확인 요청 | `GET /health` | `{"status":"ok"}` 반환 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 품목 생성 요청 | `POST /items` | `ItemCreate` 검증 → 행 저장 → `ItemRead` 응답(201) | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 목록 요청 | `GET /items` | `skip`/`limit`에 따라 `Item.id` 오름차순 조회 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 단건 요청 | `GET /items/{item_id}` | 존재하면 반환, 없으면 404 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 부분 수정 요청 | `PATCH /items/{item_id}` | 존재 확인 → 전달 필드만 적용 → commit/refresh; 없으면 404 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 재고 조정 요청 | `POST /items/{item_id}/adjust-stock` | 존재 확인 → 새 수량 계산 → 음수면 409, 아니면 저장 후 반환 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| 삭제 요청 | `DELETE /items/{item_id}` | 존재 확인 → 삭제/commit → 본문 없는 204; 없으면 404 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |

## 모듈 관계 및 제한

라우터는 `app/routers/items.py`에 있고 `app/main.py`가 router를 등록합니다. 라우터는 `app/schemas.py`의 입출력 타입, `app/models.py`의 `Item`, `app/database.py`의 세션 dependency를 사용합니다. 분석 범위에서 외부 API, 메시지 broker, 이벤트 연동은 확인되지 않았습니다.

재고 조정은 읽기·검사·쓰기 별도 단계라 동시 요청에서 race 가능성이 코드 주석에 명시됩니다. 앱 코드에는 인증 구현이 없지만 외부 배포 앞단 여부는 미확정입니다.

근거: [raw baseline — 저장소 경계와 처리 흐름](../../raw/inventory/inventory-api/baseline-spec.md), [raw baseline — 처리 흐름 및 저장소 설정](../../raw/inventory/inventory-api/baseline-spec.md), [raw baseline — 문서에 기록된 결정 및 제한](../../raw/inventory/inventory-api/baseline-spec.md).
