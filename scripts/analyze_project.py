#!/usr/bin/env python3
"""Produce a conservative, secret-safe JSON inventory of a software project."""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

IGNORED_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor", "dist", "build", "coverage", "__pycache__", ".next", ".nuxt", "target"}
SECRET_NAMES = {".env", ".env.local", ".env.production", ".env.development", "id_rsa", "id_ed25519"}
LANGUAGES = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".ts": "TypeScript",
    ".tsx": "TypeScript", ".go": "Go", ".rs": "Rust", ".java": "Java", ".kt": "Kotlin",
    ".swift": "Swift", ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".cpp": "C++",
    ".c": "C", ".vue": "Vue", ".svelte": "Svelte", ".dart": "Dart", ".scala": "Scala",
}
MANIFESTS = ["package.json", "pyproject.toml", "requirements.txt", "Pipfile", "go.mod", "Cargo.toml", "pom.xml", "build.gradle", "Gemfile", "composer.json", "pubspec.yaml"]
FRAMEWORK_MARKERS = {
    "next": "Next.js", "react": "React", "vue": "Vue", "svelte": "Svelte", "astro": "Astro",
    "express": "Express", "fastapi": "FastAPI", "django": "Django", "flask": "Flask",
    "rails": "Ruby on Rails", "spring-boot": "Spring Boot", "nuxt": "Nuxt",
}


def safe_files(root: Path):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS and not d.startswith(".terraform"))
        for name in sorted(files):
            if name in SECRET_NAMES or name.startswith(".env.") or name.endswith((".pem", ".key", ".p12")):
                continue
            yield Path(base) / name


def read_text(path: Path, limit: int = 1_000_000) -> str:
    try:
        if path.stat().st_size > limit:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def package_dependencies(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    result: set[str] = set()
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        value = data.get(key, {})
        if isinstance(value, dict):
            result.update(str(item) for item in value)
    return sorted(result)


def requirements_dependencies(path: Path) -> list[str]:
    deps = []
    for line in read_text(path).splitlines():
        line = line.strip()
        if line and not line.startswith(("#", "-")):
            deps.append(line.split(";", 1)[0].strip())
    return sorted(set(deps))


def analyze(root: Path, max_files: int) -> dict[str, Any]:
    language_counts: Counter[str] = Counter()
    files = list(safe_files(root))
    truncated = len(files) > max_files
    files = files[:max_files]
    for path in files:
        language = LANGUAGES.get(path.suffix.lower())
        if language:
            language_counts[language] += 1

    manifests = [name for name in MANIFESTS if (root / name).is_file()]
    dependencies: list[str] = []
    if (root / "package.json").is_file():
        dependencies.extend(package_dependencies(root / "package.json"))
    if (root / "requirements.txt").is_file():
        dependencies.extend(requirements_dependencies(root / "requirements.txt"))
    dependencies = sorted(set(dependencies))
    dependency_keys = {item.lower().split("[")[0].split("=")[0].split(">") [0].split("<")[0] for item in dependencies}
    frameworks = sorted({label for marker, label in FRAMEWORK_MARKERS.items() if marker in dependency_keys})

    top_level = []
    try:
        for child in sorted(root.iterdir(), key=lambda item: item.name.lower()):
            if child.name in IGNORED_DIRS or child.name in SECRET_NAMES or child.name.startswith(".env"):
                continue
            top_level.append({"name": child.name, "type": "directory" if child.is_dir() else "file"})
    except OSError:
        pass

    indicators = {
        "readme": next((p.name for p in root.iterdir() if p.is_file() and p.name.lower().startswith("readme")), None),
        "tests": any((root / name).exists() for name in ("tests", "test", "spec", "__tests__")),
        "ci": any((root / name).exists() for name in (".github/workflows", ".gitlab-ci.yml", "Jenkinsfile")),
        "docker": any((root / name).exists() for name in ("Dockerfile", "docker-compose.yml", "compose.yaml")),
    }
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project_root": str(root),
        "project_name": root.name,
        "languages": [{"name": name, "file_count": count} for name, count in language_counts.most_common()],
        "frameworks": frameworks,
        "manifests": manifests,
        "dependencies": dependencies,
        "top_level_structure": top_level,
        "indicators": indicators,
        "scan": {"files_considered": len(files), "truncated": truncated, "max_files": max_files},
        "warnings": ["Heuristic inventory only; verify conclusions against source and configuration.", "Secret-like files and dependency/build directories were excluded."],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", default=".", help="Project root (default: current directory)")
    parser.add_argument("--output", "-o", help="Write JSON to this file; otherwise print to stdout")
    parser.add_argument("--max-files", type=int, default=20_000, help="Maximum files to inspect")
    args = parser.parse_args()
    root = Path(args.project).expanduser().resolve()
    if not root.is_dir() or args.max_files < 1:
        parser.error("project must be a directory and --max-files must be positive")
    payload = json.dumps(analyze(root, args.max_files), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        output = Path(args.output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
