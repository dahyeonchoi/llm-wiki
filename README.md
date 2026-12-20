# LLM Wiki

코드와 설정에서 확인한 현재 동작 스펙을 `raw/`에 근거와 함께 보존하고, 이를 도메인 중심의 `knowledge/` Markdown으로 통합하는 독립형 지식 저장소입니다. Markdown이 원본이며 정적 Wiki는 Markdown에서 생성합니다.

## 시작하기

1. 대상 저장소를 정하고 `AGENTS.md`와 `.agents/skills/baseline-spec-extractor/SKILL.md`를 따릅니다.
2. 코드 근거를 기록한 모듈별 baseline 초안을 `raw/<domain>/<module>/baseline-spec.md`로 작성합니다.
3. 사람 검토와 미확정 질문 해소 후 `workflows/knowledge-ingest/SKILL.md`에 따라 도메인 지식을 정리합니다.
4. `python scripts/lint_docs.py`로 링크, 메타데이터, 인덱스와 raw 변경 반영 상태를 확인합니다.
5. Wiki를 로컬에서 보려면 아래 사이트 지침을 사용합니다.

LLM Wiki 전반의 검증 방법은 [범용 검증 절차](VALIDATION.md)를, 샘플 재고 API에 적용하는 구체적인 절차는 [Python 재고 API 검증 절차](VALIDATION-python-inventory-api.md)를 참고하세요.

Baseline과 PR 변경부터 knowledge 반영 및 사이트 확인까지의 Skill·Workflow 점검 방법은 [Skill 및 Workflow 검증 가이드](VALIDATION-workflows.md)를 참고하세요.

실제 대상 소스 저장소는 아직 이 프로젝트에 포함되어 있지 않습니다. 따라서 `raw/`와 `knowledge/`의 `_template`은 형식 예시일 뿐 특정 서비스의 동작을 주장하지 않습니다.

## 로컬에서 검사하고 보기

Python 3.8 이상을 권장합니다. 문서 정합성 검사는 Python 표준 라이브러리만 사용합니다.

```powershell
python scripts/lint_docs.py
```

MkDocs Material을 설치한 뒤 사이트를 생성하거나 브라우저에서 미리볼 수 있습니다.

```powershell
python -m pip install -r requirements.txt
python scripts/build_site.py
python scripts/build_site.py --serve
```

사이트의 기본 탐색에는 도메인별 `knowledge/` 문서만 표시합니다. raw 문서는 Knowledge의 근거 링크가 가리킬 때 열 수 있도록 생성물에 포함하지만, 탐색 메뉴에서는 숨깁니다. 설계서와 검증 절차는 사이트에 싣지 않습니다. 빌드 도구는 필요한 Markdown을 임시 `wiki-docs/`에 모아 MkDocs를 실행합니다. `docs_dir`와 출력 `site_dir`를 분리하고, 원본은 저장소 Markdown 하나로 유지합니다. 사이트 결과는 `site/`에 생성되며 직접 편집하지 않습니다.

## 폴더 구성

- `.agents/skills/`: 최초 스펙과 PR 변경 스펙을 추출하는 지침
- `raw/`: 모듈별 기준선과 변경 이력
- `knowledge/`: 도메인별 최신 정책·데이터·처리 흐름 문서
- `semantic-analysis/`: 검색과 관계 탐색을 돕는 Markdown/JSON 색인
- `workflows/`: 지식 통합과 문서 검사 절차
- `scripts/`: 반복 가능한 문서 검사와 사이트 생성 도구
- `DESIGN.md`: 구조, 문서 형식, 기술 선택의 근거

## 상태

공통 폴더 구조와 문서 도구가 준비되어 있습니다. 실제 도메인 기준선, 지식 문서와 PR 자동화는 분석할 소스 저장소를 연결하고 사람의 검토를 거쳐 추가해야 합니다.
