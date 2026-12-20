# LLM Wiki 저장소 작업 지침

## 기준 문서와 근거
- `raw/`와 `knowledge/`의 Markdown이 기준 문서이며, `site/`는 여기서 생성하는 결과물입니다.
- baseline과 PR 변경 기록은 추가 전용으로 관리합니다. 오류를 고칠 때는 기존 기록을 조용히 덮어쓰지 말고, 이전 기록과의 관계를 밝힌 새 정정 기록을 추가합니다.
- 정책이나 동작에 관한 사실에는 코드 또는 설정의 근거를 연결합니다. 저장소 revision, 경로, 심볼과 가능한 경우 줄 범위를 기록합니다.
- API 경로, topic 이름, 컬렉션 이름, enum 값, 오류 코드, 설정 키 등 식별자는 코드 표기를 그대로 유지합니다.
- 코드로 확인할 수 없는 의도, 실행 환경에 따라 달라지는 값, 모순, 미해결 질문을 명시합니다. 구현만 보고 사업 의도를 추측하지 않습니다.

## 분석 Skill과 작업 순서
- 저장소나 모듈의 최초 분석에는 `.agents/skills/baseline-spec-extractor`를 사용합니다.
- 변경 범위 분석에는 `.agents/skills/pr-spec-extractor`를 사용합니다.
- raw를 최신 도메인 지식으로 통합할 때 `workflows/knowledge-ingest/SKILL.md`를 따릅니다.
- 문서 정합성 점검에는 `workflows/knowledge-lint/SKILL.md`와 `python scripts/lint_docs.py`를 사용합니다.
- LLM은 코드 맥락과 도메인 의미를 분석하고, 스크립트는 반복 가능하고 결정적인 수집·검사만 수행합니다.

## 문서 편집
- 사람과 LLM이 같은 Markdown 원본을 사용합니다.
- 도메인 페이지를 추가·삭제·이름 변경하면 해당 `index.md`도 함께 갱신합니다.
- knowledge 문서에 raw 출처와 필요한 관련 문서 링크를 둡니다.
- 템플릿에 근거 없는 사실을 채우지 말고, 확인되지 않은 사항은 그대로 표시합니다.
- Python을 사용할 수 있으면 문서 변경을 제안하기 전에 lint를 실행합니다. 생성된 `site/` 파일을 직접 편집하지 않습니다.
