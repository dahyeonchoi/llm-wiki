# LLM Wiki Skill 및 Workflow 검증 가이드

이 문서는 baseline과 PR 변경을 분석해 raw를 만들고 knowledge와 Web Wiki에 반영하는 전체 절차를 점검하는 방법을 정리합니다. `<대상 저장소 경로>`, `<commit SHA>`, `<PR 자료>`를 실제 값으로 바꿔 사용하세요.

대상 코드 저장소와 이 LLM Wiki 저장소는 별도 경로에 둘 수 있습니다. Codex가 두 저장소를 모두 읽을 수 있게 작업공간에 열고, 분석 입력에 대상 저장소 경로와 고정한 revision을 명시합니다.

## 1. Baseline Spec Extractor

아래 요청으로 baseline Skill을 실행합니다.

> `.agents/skills/baseline-spec-extractor/SKILL.md` 지침에 따라 대상 저장소 `<경로>`의 commit `<SHA>`를 분석해줘. 먼저 저장소 지침, 디렉터리 구조, 진입점과 테스트를 살펴보고 domain/module 경계를 제안해줘. 코드·설정·테스트 근거를 연결한 `review_required` baseline 초안을 `raw/`에 작성해줘. 분석 범위와 제외 경로, 확인이 필요한 질문도 보고해줘. 기존 raw 문서는 덮어쓰지 마.

### 확인 기준

- baseline metadata에 대상 revision 전체 SHA가 기록되어 있다.
- 정책과 동작의 사실마다 근거 경로, 심볼, 가능한 경우 줄 범위가 연결되어 있다.
- 포함·제외 범위와 제외 사유가 설명되어 있다.
- 근거가 없거나 코드만으로 확인할 수 없는 내용은 추측하지 않고 미확정으로 표시한다.
- 기존 baseline과 변경 기록은 덮어쓰지 않는다.

## 2. Baseline 검토와 승인

초안을 고정한 대상 revision과 대조합니다.

> `raw/<domain>/<module>/baseline-spec.md`의 각 정책과 동작을 대상 코드 `<경로>`의 commit `<SHA>`에서 대조해줘. 사실별로 `확인`, `수정 필요`, `미확정`을 표시하고 근거를 붙여줘. raw 파일은 수정하지 말고 검토 결과와 미확정 질문을 별도 보고서로 작성해줘.

검토를 마치고 미확정 사항을 처리하기 전까지 raw 상태는 `review_required`로 유지합니다. 현재 raw 형식과 Skill에는 승인 상태 이름과 승인 절차가 명시되어 있지 않으므로, 팀에서 `approved` 등의 상태값과 승인 기준을 정하고 일관되게 적용해야 합니다.

## 3. Knowledge Ingest

승인된 baseline을 도메인 지식으로 통합합니다.

> `workflows/knowledge-ingest/SKILL.md` 지침에 따라 승인된 `raw/<domain>/` 문서를 읽고 `knowledge/<domain>/`를 생성하거나 갱신해줘. 정책, 데이터 구조, 처리 흐름, 예외, 모듈 관계를 도메인 관점으로 통합하고, 각 내용에서 근거 raw 문서로 연결해줘. `index.md`도 갱신하고 raw 원본은 수정하지 마. 충돌과 미해결 질문이 있으면 별도로 보고해줘.

`review_required` raw 처리도 점검하려면 다음 요청을 별도로 사용합니다.

> 입력 raw 중 `status: review_required`인 문서가 있는지 먼저 확인해줘. 그 내용을 승인된 현재 지식으로 단정하거나 기존 knowledge를 대체하지 말고, 검토 중 사실과 기존 승인 지식을 구분해줘. 문서 상태와 보류 이유를 보고하고 raw는 수정하지 마.

현재 Knowledge Ingest Skill에는 `review_required` 상태를 다루는 규칙이 명시되어 있지 않습니다. 이 점검 결과를 보고하고, 상태별 처리 기준이 필요하면 Skill 지침을 보완합니다.

## 4. PR Spec Extractor

PR 제목·본문, base/head SHA, diff, 변경 파일 전체, 관련 코드와 기존 raw를 입력합니다.

> `.agents/skills/pr-spec-extractor/SKILL.md` 지침에 따라 `<PR 제목/본문>`, base `<SHA>`, head `<SHA>`, diff와 변경 파일을 분석해줘. 주변 호출부·설정·테스트를 따라가서 변경 전후 동작을 확인하고, 원자적인 변경을 ADD/UPDATE/DELETE로 분류해줘. 관련 raw는 보존하고, 새 raw 변경 기록과 `reports/<change-id>-analysis.md` 초안을 작성해줘. 영향을 받는 knowledge 페이지, 근거, 미해결 질문도 보고해줘.

### 확인 기준

- PR 의도와 코드에 구현된 동작을 구분한다.
- 변경 전후 사실에 base/head 근거를 각각 연결한다.
- 변경 유형이 ADD, UPDATE, DELETE에 맞고, 실제로 영향받는 모듈과 knowledge 페이지가 식별되어 있다.
- 기존 baseline과 이전 변경 기록은 수정되지 않는다.
- 개발 가이드 후보는 반영·승인된 사실과 구분한다.

## 5. PR 변경을 Knowledge에 반영

PR raw 변경 기록과 분석 보고서를 검토하고 승인한 뒤 Knowledge Ingest를 실행합니다. 입력에는 기존 knowledge, 관련 baseline raw, 새 PR 변경 raw를 함께 포함합니다.

> `workflows/knowledge-ingest/SKILL.md` 지침에 따라 `<domain>`의 기존 knowledge와 관련 raw baseline, 방금 추가된 `raw/<domain>/<module>/changes/.../<change-id>.md`를 함께 읽어줘. 새 변경이 현재 유효한 정책·데이터 구조·처리 흐름에 미치는 영향을 분석하고 관련 knowledge 페이지와 `index.md`를 갱신해줘. 과거 raw 기록은 보존하고, 변경 근거와 미해결 충돌을 표시해줘.

Ingest가 변경 raw를 그대로 복사하지 않고 기존 knowledge와 함께 검토했는지, 삭제된 동작이 현재 기능으로 남지 않았는지, raw 이력이 보존됐는지 확인합니다.

## 6. Knowledge Lint

정상 문서 상태에서 먼저 실행합니다.

```powershell
python scripts/lint_docs.py
```

음성 사례는 원본이 아닌 별도 임시 복사본에서 시험합니다. broken link, 필수 metadata 누락, index에서 빠진 페이지, 잘못된 raw 변경 참조를 하나씩 넣고 다음을 확인합니다.

- 문제 유형과 관련 문서 경로가 보고되는가?
- 기계적으로 확인할 오류와 의미 검토가 필요한 항목이 구분되는가?
- 검사 과정에서 raw가 수정되지 않는가?

스크립트는 Markdown 링크, metadata, index와 raw 변경 참조 등 반복 검사를 수행합니다. 정책 충돌이나 변경 내용의 의미상 반영 여부는 `workflows/knowledge-lint/SKILL.md`를 적용해 사람이 검토해야 합니다.

## 7. Web Wiki 빌드

```powershell
python scripts/build_site.py
python scripts/build_site.py --serve
```

로컬 사이트에서 다음을 확인합니다.

- 도메인 knowledge 문서를 탐색할 수 있다.
- 문서 간 링크와 knowledge에서 raw 출처로 가는 링크가 동작한다.
- 설계 문서와 검증 절차는 사용자 메뉴에 표시되지 않는다.
- 사이트 내용이 Markdown 원본과 일치한다.
- 생성된 `site/`를 직접 수정하지 않는다.

## 8. End-to-end 확인 순서

### 최초 baseline

```text
대상 코드와 고정 SHA
→ baseline-spec-extractor
→ raw 검토 및 승인
→ knowledge-ingest
→ knowledge-lint 및 lint_docs.py
→ build_site.py와 사이트 확인
```

### PR 변경

```text
PR 자료와 base/head SHA
→ pr-spec-extractor
→ 변경 raw 및 분석 보고서 검토·승인
→ knowledge-ingest (기존 knowledge + baseline raw + 새 변경 raw)
→ knowledge-lint 및 lint_docs.py
→ build_site.py와 변경 반영 확인
```

각 단계에서 입력, 생성 문서, 근거, 검사 결과를 기록하면 누락이 생긴 단계를 찾기 쉽습니다. 의미상 충돌이나 미확정 질문은 자동 lint 통과 여부와 별도로 보고하고 해결해야 합니다.
