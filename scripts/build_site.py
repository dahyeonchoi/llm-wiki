#!/usr/bin/env python3
"""Markdown 원본을 임시 문서 폴더에 모아 MkDocs Material 사이트를 생성합니다."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).absolute().parents[1]
DOCS = (ROOT / "wiki-docs").absolute()
SITE = (ROOT / "site").absolute()


def public_markdown() -> list[Path]:
    paths = [ROOT / "index.md"]
    for folder in (ROOT / "knowledge", ROOT / "raw"):
        paths.extend(folder.rglob("*.md"))
    return sorted(
        p for p in paths
        if p.is_file() and "_template" not in p.parts
        and p != ROOT / "raw" / "index.md"
        and not any(part.startswith(".") for part in p.relative_to(ROOT).parts)
    )


def stage() -> None:
    if DOCS.exists():
        if DOCS.parent != ROOT or DOCS.name != "wiki-docs":
            raise RuntimeError(f"Refusing to replace unexpected staging path: {DOCS}")
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True)
    for source in public_markdown():
        target = DOCS / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="사이트를 빌드하는 대신 로컬 미리보기를 실행합니다")
    args = parser.parse_args()
    config = ROOT / "mkdocs.yml"
    if not config.exists():
        print("mkdocs.yml 파일을 찾을 수 없습니다.", file=sys.stderr)
        return 2
    stage()
    try:
        command = [sys.executable, "-m", "mkdocs", "serve" if args.serve else "build", "--config-file", str(config)]
        return subprocess.call(command, cwd=ROOT)
    finally:
        if DOCS.exists() and DOCS.parent == ROOT and DOCS.name == "wiki-docs":
            shutil.rmtree(DOCS)


if __name__ == "__main__":
    raise SystemExit(main())
