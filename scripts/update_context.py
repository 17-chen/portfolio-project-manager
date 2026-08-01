#!/usr/bin/env python3
"""Apply explicit status updates to project memory files."""

from __future__ import annotations

import argparse
import re
from datetime import date, datetime
from pathlib import Path


def replace_status(text: str, status: str, today: str) -> str:
    text = re.sub(r"^> 最后更新：.*$", f"> 最后更新：{today}", text, count=1, flags=re.MULTILINE)
    marker = "- 进行中："
    replacement = f"{marker}{status}"
    if re.search(rf"^{re.escape(marker)}.*$", text, flags=re.MULTILINE):
        return re.sub(rf"^{re.escape(marker)}.*$", replacement, text, count=1, flags=re.MULTILINE)
    return text.rstrip() + f"\n\n## 当前状态\n\n{replacement}\n"


def update_changelog(text: str, change: str, next_step: str | None, today: str) -> str:
    heading = f"## {today}"
    entry = f"\n{heading}\n\n### 修改\n\n- {change}\n"
    if next_step:
        entry += f"\n### 下一步\n\n- {next_step}\n"
    if heading not in text:
        first_heading = re.search(r"^## ", text, flags=re.MULTILINE)
        position = first_heading.start() if first_heading else len(text)
        return text[:position].rstrip() + "\n" + entry + "\n" + text[position:].lstrip()
    start = text.index(heading) + len(heading)
    end_match = re.search(r"^## ", text[start:], flags=re.MULTILINE)
    end = start + end_match.start() if end_match else len(text)
    section = text[start:end].rstrip() + f"\n\n### 修改（补充）\n\n- {change}\n"
    if next_step:
        section += f"\n### 下一步（补充）\n\n- {next_step}\n"
    return text[:start] + section + "\n" + text[end:]


def write_or_preview(path: Path, content: str, dry_run: bool) -> None:
    if dry_run:
        print(f"--- {path} ---")
        print(content, end="" if content.endswith("\n") else "\n")
    else:
        path.write_text(content, encoding="utf-8")
        print(f"updated {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", default=".", help="Project root")
    parser.add_argument("--status", help="Replace the PROJECT_CONTEXT current in-progress status")
    parser.add_argument("--change", help="Append an explicit CHANGELOG change")
    parser.add_argument("--next-step", help="Append a next step with the changelog entry")
    parser.add_argument("--dry-run", action="store_true", help="Print resulting files without writing")
    args = parser.parse_args()
    if not args.status and not args.change:
        parser.error("provide --status and/or --change")
    root = Path(args.project).expanduser().resolve()
    if not root.is_dir():
        parser.error("project must be a directory")
    today = date.today().isoformat()
    if args.status:
        path = root / "PROJECT_CONTEXT.md"
        if not path.is_file():
            parser.error(f"missing {path}; initialize it first")
        write_or_preview(path, replace_status(path.read_text(encoding="utf-8"), args.status, today), args.dry_run)
    if args.change:
        path = root / "CHANGELOG.md"
        if path.exists():
            original = path.read_text(encoding="utf-8")
        else:
            original = "# Changelog\n\n"
        write_or_preview(path, update_changelog(original, args.change, args.next_step, today), args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
