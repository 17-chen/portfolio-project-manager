# Portfolio Project Manager

一个面向 Codex 等 AI Coding Agent 的项目上下文管理 Skill。它通过结构化文档、可复用模板和无第三方依赖的 Python 工具，在不同会话之间保存项目状态、技术决策、任务和交接信息。

## 功能

- 初始化并恢复项目上下文
- 基于仓库证据识别语言、框架、依赖和目录结构
- 维护 `PROJECT_CONTEXT.md`、`TODO.md`、`CHANGELOG.md`、`ARCHITECTURE.md` 和 `DECISION_LOG.md`
- 生成跨会话 `PROJECT_HANDOFF.md`
- 提供 Portfolio Mode 与项目健康检查模板
- 通过“未知/待确认”与变更前说明降低 AI 幻觉和误改风险

## 安装

将整个目录复制到 Codex 的 skills 目录：

```bash
cp -R portfolio-project-manager "${CODEX_HOME:-$HOME/.codex}/skills/"
```

重启或刷新 Codex 后，可显式调用：

```text
使用 $portfolio-project-manager 分析当前仓库并初始化项目上下文。
```

## CLI 示例

```bash
python3 scripts/analyze_project.py /path/to/project --output /tmp/analysis.json
python3 scripts/generate_context.py /tmp/analysis.json --project-root /path/to/project --output /path/to/project/PROJECT_CONTEXT.md
python3 scripts/update_context.py /path/to/project --status "认证功能开发完成" --change "新增登录接口" --next-step "补充端到端测试"
```

所有脚本仅使用 Python 标准库。查看完整参数：`python3 scripts/<script>.py --help`。

## 目录

```text
portfolio-project-manager/
├── SKILL.md
├── agents/openai.yaml
├── assets/templates/
├── references/
├── scripts/
└── README.md
```

## 安全约定

- 分析脚本不会读取或输出 `.env` 内容、密钥或凭据。
- 生成脚本默认不覆盖已有文件；覆盖必须显式传入 `--force`。
- 更新脚本只写入明确提供的状态、变更和下一步；可用 `--dry-run` 预览。

## License

MIT
