#!/usr/bin/env python3
"""LLM Wiki의 Markdown과 JSON 기록을 외부 패키지 없이 결정적으로 검사합니다."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).absolute().parents[1]
SKIP_PARTS = {"_template", "site"}
FRONTMATTER = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", re.S)
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$", re.M)
BACKTICK = re.compile(r"`([^`]+)`")
IDENTIFIER = re.compile(r"(?:/[^\s`]+|[A-Z][A-Z0-9_]{2,}|[a-z][a-z0-9_-]*(?:\.[a-zA-Z0-9_-]+)+)")


def markdown_files() -> list[Path]:
    return [p for p in ROOT.rglob("*.md") if not any(part in SKIP_PARTS for part in p.parts)]


def parse_frontmatter(path: Path, text: str, errors: list[str]) -> dict[str, str]:
    if not ({"raw", "knowledge"} & set(path.parts)):
        return {}
    match = FRONTMATTER.match(text)
    if not match:
        errors.append(f"{rel(path)}: YAML frontmatter가 없거나 형식이 잘못되었습니다")
        return {}
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#") or line[:1].isspace():
            continue
        if ":" not in line:
            errors.append(f"{rel(path)}: frontmatter 줄의 형식이 잘못되었습니다: {line}")
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip("\"'")
    for required in ("title", "doc_type"):
        if not fields.get(required):
            errors.append(f"{rel(path)}: 필수 메타데이터 `{required}`가 없습니다")
    if "knowledge" in path.parts and path.name != "index.md":
        for required in ("domain", "last_updated", "sources"):
            if not fields.get(required):
                errors.append(f"{rel(path)}: 필수 메타데이터 `{required}`가 없습니다")
    if "raw" in path.parts and path.name not in {"index.md", "change-record.md"}:
        if not fields.get("source_revision"):
            errors.append(f"{rel(path)}: 필수 메타데이터 `source_revision`이 없습니다")
    return fields


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def slug(heading: str) -> str:
    value = heading.lower().strip().replace("`", "")
    value = re.sub(r"[^\w\- ]", "", value, flags=re.UNICODE)
    return re.sub(r"\s+", "-", value)


def check_links(path: Path, text: str, known_files: set[Path], errors: list[str]) -> None:
    # Code samples may intentionally contain placeholder paths; they are not document links.
    prose = re.sub(r"(?ms)^```.*?^```\s*", "", text)
    anchors = {slug(h) for h in HEADING.findall(prose)}
    for target in LINK.findall(prose):
        target = target.strip()
        if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
            if target.startswith("#") and target[1:] not in anchors:
                errors.append(f"{rel(path)}: 제목 연결 대상 `{target}`을 찾을 수 없습니다")
            continue
        dest, _, anchor = target.partition("#")
        candidate = (path.parent / dest).absolute()
        if candidate.is_dir():
            candidate = candidate / "index.md"
        if candidate not in known_files and not candidate.exists():
            errors.append(f"{rel(path)}: 문서 링크 `{target}`의 대상을 찾을 수 없습니다")
        elif anchor and candidate.suffix == ".md" and candidate.exists():
            target_text = candidate.read_text(encoding="utf-8")
            if slug(anchor.replace("-", " ")) not in {slug(h) for h in HEADING.findall(target_text)} and anchor not in {slug(h) for h in HEADING.findall(target_text)}:
                errors.append(f"{rel(path)}: 제목 연결 대상 `{target}`을 찾을 수 없습니다")


def check_indexes(files: list[Path], errors: list[str]) -> None:
    for root_name in ("knowledge", "raw"):
        # raw는 모듈 단위로 관리하므로 도메인 인덱스를 요구하지 않습니다.
        if root_name == "raw":
            continue
        root = ROOT / root_name
        if not root.exists():
            continue
        for domain in (p for p in root.iterdir() if p.is_dir() and p.name != "_template"):
            index = domain / "index.md"
            if not index.exists():
                errors.append(f"{rel(domain)}: index.md가 없습니다")
                continue
            body = index.read_text(encoding="utf-8")
            for page in domain.rglob("*.md"):
                if page == index or any(part in SKIP_PARTS for part in page.parts):
                    continue
                if page.name in {"baseline-spec.md", "change-record.md"}:
                    continue
                local = page.relative_to(domain).as_posix()
                if local not in body:
                    errors.append(f"{rel(page)}: {rel(index)}에 문서 링크가 없습니다")


def check_raw_change_freshness(files: list[Path], errors: list[str]) -> None:
    knowledge_text = "\n".join(p.read_text(encoding="utf-8") for p in files if "knowledge" in p.parts)
    for change in (ROOT / "raw").rglob("*.md"):
        if any(part in SKIP_PARTS for part in change.parts) or change.name in {"index.md", "baseline-spec.md"}:
            continue
        if rel(change) not in knowledge_text and change.name not in knowledge_text:
            errors.append(f"{rel(change)}: Knowledge에서 이 raw 변경 기록을 참조하지 않습니다. 통합을 수행하거나 스펙 변경이 아님을 표시하세요")


def check_identifier_candidates(files: list[Path], warnings: list[str]) -> None:
    raw_text = "\n".join(p.read_text(encoding="utf-8") for p in files if "raw" in p.parts)
    raw_ids = {token for token in BACKTICK.findall(raw_text) if IDENTIFIER.fullmatch(token)}
    if not raw_ids:
        return
    for path in files:
        if "knowledge" not in path.parts:
            continue
        for token in BACKTICK.findall(path.read_text(encoding="utf-8")):
            if IDENTIFIER.fullmatch(token) and token not in raw_ids:
                warnings.append(f"{rel(path)}: 식별자 `{token}`가 raw에 동일한 표기로 없습니다(검토 후보)")


def check_json(errors: list[str]) -> None:
    expected = {"identifiers.json": "identifiers", "relationships.json": "relationships"}
    for filename, key in expected.items():
        path = ROOT / "semantic-analysis" / filename
        if not path.exists():
            errors.append(f"semantic-analysis/{filename}: required index missing")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel(path)}:{exc.lineno}: JSON 형식 오류: {exc.msg}")
            continue
        if not isinstance(data.get("schema_version"), int) or not isinstance(data.get(key), list):
            errors.append(f"{rel(path)}: 정수형 schema_version과 배열 `{key}`가 필요합니다")


def main() -> int:
    files = markdown_files()
    known = {p.absolute() for p in files}
    errors: list[str] = []
    warnings: list[str] = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        parse_frontmatter(path, text, errors)
        check_links(path, text, known, errors)
    check_indexes(files, errors)
    check_raw_change_freshness(files, errors)
    check_identifier_candidates(files, warnings)
    check_json(errors)
    for warning in warnings:
        print(f"검토 {warning}")
    for error in errors:
        print(f"오류 {error}")
    if errors:
        print(f"\n문서 검사 실패: 오류 {len(errors)}건, 검토 후보 {len(warnings)}건.")
        return 1
    print(f"문서 검사 통과: Markdown {len(files)}개, 식별자 검토 후보 {len(warnings)}건.")
    print("정책 의미 충돌과 raw 내용의 완전한 반영 여부는 LLM/사람의 검토가 필요합니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
