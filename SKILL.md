---
name: portfolio-project-manager
description: Maintain durable project memory and lightweight delivery management for software repositories. Use when Codex needs to initialize or restore project context across chats, inspect an unfamiliar codebase, maintain PROJECT_CONTEXT.md/TODO.md/CHANGELOG.md/ARCHITECTURE.md/DECISION_LOG.md, prepare PROJECT_HANDOFF.md, record technical decisions, run a project health check, or improve a repository for portfolio and GitHub presentation without disregarding existing architecture.
---

# Portfolio Project Manager

Preserve evidence-backed project memory across sessions. Treat repository files and Git history as the source of truth; distinguish observed facts from inferences and unknowns.

## Select the workflow

- For a repository without project-memory documents, read [initialization.md](references/initialization.md).
- For normal implementation work, read [development.md](references/development.md).
- Before completing a meaningful task, read [completion.md](references/completion.md).
- For a new chat, agent, or handoff, read [migration.md](references/migration.md).
- For portfolio presentation or health scoring, read [portfolio-and-health.md](references/portfolio-and-health.md).

Read only the relevant reference. Templates live in `assets/templates/`; copy and adapt them rather than inventing competing formats.

## Restore context first

Before planning or editing, look for and read, in order:

1. `PROJECT_CONTEXT.md`
2. repository `README.md`
3. `TODO.md`
4. `ARCHITECTURE.md`
5. `DECISION_LOG.md`
6. applicable repository instructions such as `AGENTS.md`

Then inspect manifests, source layout, tests, configuration, and recent Git history as needed. Summarize:

```text
项目状态加载完成。
当前目标：
当前阶段：
已完成：
正在开发：
下一步：
风险：
```

If a field is not supported by evidence, write `未知/待确认`; do not fill gaps with assumptions.

## Guardrails

- Preserve the current architecture, technology stack, behavior, and user-owned changes unless the user authorizes a change.
- Do not claim a feature is complete without evidence from code, tests, or project records.
- Do not add dependencies unless they are necessary and compatible with the repository.
- Never copy secrets or full environment-variable values into project-memory files.
- Treat generated analysis as a starting point; verify it against source files.
- Keep documentation edits proportional to the implementation. Do not mark unrelated TODO items complete.

Before a material architecture, dependency, data-model, or behavior change, state:

```text
当前情况：
计划修改：
修改原因：
影响范围：
其他方案：
```

Ask for direction when the choice materially changes scope or product behavior.

## Use the scripts

Run all commands from the skill directory or pass absolute paths.

```bash
python3 scripts/analyze_project.py /path/to/project --output /tmp/project-analysis.json
python3 scripts/generate_context.py /tmp/project-analysis.json --project-root /path/to/project --output /tmp/PROJECT_CONTEXT.md
python3 scripts/update_context.py /path/to/project --status "当前状态摘要" --change "完成的变更" --next-step "下一步"
```

`analyze_project.py` and `generate_context.py` do not overwrite existing files unless `--force` is supplied. `update_context.py` writes only the explicitly requested updates; use `--dry-run` to preview.

## Definition of done

Before reporting completion:

1. Verify the requested implementation in proportion to its risk.
2. Update relevant project-memory files only when facts changed.
3. Record an enduring technical choice in `DECISION_LOG.md`, not routine edits.
4. Record user-visible or meaningful engineering changes in `CHANGELOG.md`.
5. Leave concrete next steps and unresolved risks.
6. Report what was verified and what remains unknown.
