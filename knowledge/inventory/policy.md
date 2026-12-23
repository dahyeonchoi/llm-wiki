---
title: Inventory 정책
doc_type: knowledge_policy
domain: inventory
tags: [inventory, policy]
last_updated: 2026-12-20
sources: ../../raw/inventory/inventory-api/baseline-spec.md
---

# Inventory 정책

> 요약: 요청 유효성은 스키마에서 검사하며, 품목 상태 충돌과 무결성 오류는 HTTP 충돌로 응답합니다.

## 입력 검증

- `name`은 1–100자, `sku`는 1–50자입니다. `price`는 0 이상이고 최대 10자리 및 소수점 이하 2자리입니다. `quantity`는 0 이상 정수입니다.
- PATCH는 전달된 필드만 반영하고 명시적 `null`을 거부합니다. 재고 조정 `amount`는 정수이며 0은 허용하지 않습니다.
- 검증 실패는 FastAPI/Pydantic 요청 검증 응답 422로 처리됩니다.

근거: [baseline — 데이터 및 입력 규칙](../../raw/inventory/inventory-api/baseline-spec.md), [baseline — HTTP 동작과 정책](../../raw/inventory/inventory-api/baseline-spec.md).

## SKU 무결성

DB의 `sku` 컬럼은 unique/index 설정입니다. commit 중 발생하는 모든 `IntegrityError`는 rollback 후 409 `Item with SKU '<sku>' already exists`로 변환됩니다. 구현은 예외가 실제 SKU 충돌인지 구분하지 않습니다. 테스트에서 확인된 대표 사례는 중복 SKU입니다.

근거: [baseline — 데이터 및 입력 규칙](../../raw/inventory/inventory-api/baseline-spec.md), [baseline — HTTP 동작과 정책](../../raw/inventory/inventory-api/baseline-spec.md).

## 재고 조정

`POST /items/{item_id}/adjust-stock`는 현재 `quantity`와 `amount`를 더합니다. 결과가 0 미만이면 409 `Insufficient stock: quantity is ..., cannot remove ...`를 반환하며 요청에서 품목을 변경하지 않습니다. 코드는 읽기·검사·쓰기 단계 사이의 동시성 race 가능성을 명시합니다.

근거: [baseline — HTTP 동작과 정책](../../raw/inventory/inventory-api/baseline-spec.md).

## 미확정 사항

- README는 SKU를 대소문자 구분한다고 설명합니다. 모든 지원 DB에서 동일한 비교 동작을 보장하는 계약인지 추가 확인이 필요합니다.
- 저장소 앱 코드에는 인증 구현이 없습니다. 실제 배포에서 gateway/proxy가 인증을 제공하는지는 이 저장소 범위 밖입니다.
- migration 도입 및 재고 동시성 제어에 대한 운영 결정은 baseline에서 확인되지 않았습니다.

근거: [baseline — 문서에 기록된 결정 및 제한](../../raw/inventory/inventory-api/baseline-spec.md), [baseline — 확인이 필요한 질문](../../raw/inventory/inventory-api/baseline-spec.md).
