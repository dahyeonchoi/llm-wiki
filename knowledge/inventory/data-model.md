---
title: Inventory 데이터 모델
doc_type: knowledge_data_model
domain: inventory
tags: [inventory, data]
last_updated: 2026-12-20
sources: ../../raw/inventory/inventory-api/baseline-spec.md
---

# Inventory 데이터 모델

> 요약: `Item` 행과 Pydantic 요청·응답 스키마가 HTTP 입력 제약과 SQLite 저장 필드를 나눠 정의합니다.

## `Item`

| 필드 | 타입 | 필수 여부 | 제약 / 허용값 | 근거 |
|---|---|---|---|---|
| `id` | 정수 (`int | None` ORM; `int` 응답) | 생성 전 DB 할당, 응답 필수 | primary key; SQLite 자동 증가 설정 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| `name` | 문자열 | 생성 시 필수; 수정 시 선택 | 요청 길이 1–100 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| `sku` | 문자열 | 생성 시 필수; 수정 시 선택 | 길이 1–50; DB unique 및 index | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| `price` | `Decimal` | 생성 시 필수; 수정 시 선택 | 0 이상; 최대 10자리, 소수점 이하 2자리; 응답 JSON 문자열 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |
| `quantity` | 정수 | 생성 시 필수; 수정 시 선택 | 요청 스키마에서 0 이상 | [raw baseline](../../raw/inventory/inventory-api/baseline-spec.md) |

`ItemCreate`는 모든 `ItemBase` 필드를 요구합니다. `ItemUpdate`는 네 필드를 모두 선택적으로 받지만 명시적 `null`은 거부합니다. `StockAdjustment`는 별도 입력으로, `amount` 정수는 0이 아니어야 합니다.

## 저장과 API 표현 간 차이

최소 길이 및 음수 방지 제약은 요청 스키마에서 확인됩니다. `Item.quantity` ORM 필드 자체에는 별도의 음수 제약이 없습니다. 따라서 API 검증 규칙과 저장 모델의 직접 제약을 같은 것으로 간주하면 안 됩니다. `sku` unique는 DB 컬럼 제약입니다.

근거: [raw baseline — 데이터 및 입력 규칙](../../raw/inventory/inventory-api/baseline-spec.md).
