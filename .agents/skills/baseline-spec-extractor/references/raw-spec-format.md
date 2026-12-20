# 원본 기준선 문서 형식

실제 모듈의 baseline은 아래 구조를 사용합니다. 자리표시자를 모두 바꾸고, 해당하지 않는 항목은 그 이유를 먼저 기록한 뒤 생략합니다. 예시용 업무 사실을 실제 프로젝트 문서에 복사하지 않습니다.

```markdown
---
title: <사람이 읽기 쉬운 모듈 baseline 제목>
doc_type: raw_baseline
domain: <도메인 식별자>
module: <모듈 식별자>
status: review_required
source_revision: <전체 git commit SHA>
extracted_at: YYYY-MM-DD
scope:
  included: [<저장소 기준 포함 경로>]
  excluded: [<제외 경로와 사유>]
sources:
  - path: <저장소 기준 경로>
    symbol: <클래스.메서드, 함수, 설정 키 또는 문서 절>
    lines: <시작-끝>
---

# <모듈> baseline

## 도메인 책임
<근거로 확인한 책임 또는 미확인 상태>

## 데이터 규칙
### <개념 또는 레코드>
- 규칙:
- 근거: `<경로>@<revision>`, `<심볼>`, 줄 `<n-m>`.
- 확실성: verified | partial | unresolved

## 정책과 검증
## 처리 흐름
## 예외와 실패 동작
## 설정
## 외부 인터페이스와 식별자
## 의존 관계
## 결정 배경
## 확인 필요
## 분석 범위와 한계
```

근거는 저장소를 다시 확인할 수 있도록 기록합니다. 전체 commit SHA로 정확한 revision을 식별하고, 경로·심볼·줄 범위로 해당 위치를 찾게 합니다. 저장소 호스트에서 commit permalink를 제공하면 이 정보를 유지하면서 링크를 추가합니다.
