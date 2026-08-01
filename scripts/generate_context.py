#!/usr/bin/env python3
"""Render PROJECT_CONTEXT.md from analyze_project.py JSON."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any


def joined(values: list[str], empty: str = "未知/待确认") -> str:
    return "、".join(values) if values else empty


def render(data: dict[str, Any], project_root: Path | None) -> str:
    languages = [str(item.get("name")) for item in data.get("languages", []) if isinstance(item, dict) and item.get("name")]
    frameworks = [str(item) for item in data.get("frameworks", [])]
    dependencies = [str(item) for item in data.get("dependencies", [])]
    manifests = [str(item) for item in data.get("manifests", [])]
    indicators = data.get("indicators", {}) if isinstance(data.get("indicators"), dict) else {}
    frontend = joined([f for f in frameworks if f in {"React", "Vue", "Svelte", "Next.js", "Nuxt", "Astro"}])
    backend = joined([f for f in frameworks if f in {"Express", "FastAPI", "Django", "Flask", "Ruby on Rails", "Spring Boot"}])
    deployment = "Docker 配置存在（具体方式待确认）" if indicators.get("docker") else "未知/待确认"
    dep_text = "、".join(dependencies[:30]) if dependencies else "未知/待确认"
    if len(dependencies) > 30:
        dep_text += f"（另有 {len(dependencies) - 30} 项，见分析 JSON）"
    evidence = [f"- `{item}`" for item in manifests]
    if indicators.get("readme"):
        evidence.append(f"- `{indicators['readme']}`")
    if project_root:
        evidence.append(f"- 项目根目录：`{project_root}`")
    if not evidence:
        evidence.append("- 自动目录扫描（需人工核实）")
    return f"""# 项目上下文

> 最后更新：{date.today().isoformat()}
> 本文件由结构化分析初始化；产品信息、状态和推断必须人工核实。

## 项目基本信息

- 项目名称：{data.get('project_name') or '未知/待确认'}
- 项目目标：未知/待确认
- 目标用户：未知/待确认

## 产品愿景

- 解决的问题：未知/待确认
- 创建原因：未知/待确认

## 技术架构

- 编程语言：{joined(languages)}
- 前端：{frontend}
- 后端：{backend}
- 数据库：未知/待确认
- AI 模型：未知/待确认
- 部署方式：{deployment}
- 检测到的框架：{joined(frameworks)}
- 依赖：{dep_text}

## 当前状态

- 已完成：未知/待确认
- 进行中：未知/待确认
- 计划：未知/待确认

## 重要设计决策

- 决策：未知/待确认
- 原因：未知/待确认

## 约束条件

- AI 不允许修改的内容：未知/待确认

## 已知问题

- 自动分析不能证明功能完成度、运行状态或产品意图。

## 下一步任务

- [ ] 核对技术栈与入口
- [ ] 补充产品目标、当前状态和修改约束
- [ ] 运行项目测试或构建并记录结果

## 证据来源

{chr(10).join(evidence)}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", help="JSON produced by analyze_project.py")
    parser.add_argument("--project-root", help="Optional project root to cite")
    parser.add_argument("--output", "-o", help="Output path; defaults to stdout")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing output file")
    args = parser.parse_args()
    analysis_path = Path(args.analysis).expanduser().resolve()
    try:
        data = json.loads(analysis_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(f"cannot read valid analysis JSON: {exc}")
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        parser.error("unsupported or missing analysis schema_version")
    project_root = Path(args.project_root).expanduser().resolve() if args.project_root else None
    text = render(data, project_root)
    if args.output:
        output = Path(args.output).expanduser().resolve()
        if output.exists() and not args.force:
            parser.error(f"output exists: {output}; pass --force to overwrite")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
