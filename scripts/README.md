# 스크립트

`lint_docs.py`는 Markdown 링크, 필수 메타데이터, 도메인 인덱스, raw 변경 참조, semantic-analysis JSON 구조를 반복 검사하며 외부 패키지가 필요하지 않습니다. 식별자 추출이 불완전할 수 있으므로 식별자 불일치는 검토 후보로 보고합니다. 사업 정책 충돌과 의미상 최신성은 LLM Workflow와 사람의 검토가 필요합니다.

저장소 루트에서 `python scripts/lint_docs.py`를 실행합니다. 스크립트는 문서를 수정하지 않습니다.
