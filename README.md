# My-AI-University 2.0

> **Personal AI University & AI Agent System**  
> 从个人大学成长管理系统，进化为真正可运行、可扩展的个人 AI Agent 学习与工作台。

## 当前状态

- **当前状态**：✅ **完整学习与运行平台已建成**（V1.0 知识库 + V2.0 六大助手 + V3.0 安全自动化 + V4.0 FastAPI Web 工作台与 Agent 引擎）
- **核心入口指南**：👉 必读 [LEARNING_GUIDE.md](./LEARNING_GUIDE.md)（含启动命令、源码跟学路线与 5 个二次开发里程碑）
- **核心方向**：AI Agent 应用开发 + 全栈与后端工程能力（目标：大型科技公司）
- **核心技术栈**：Python（工程化 / FastAPI / Agent）→ PostgreSQL / RAG → TypeScript / React / Next.js（后期引入）

## 一键启动平台（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 启动本地 Web 工作台（默认地址 http://127.0.0.1:8000）
.\.venv\Scripts\python.exe 07-platform/run.py

# 运行全仓代码规范检查与单元测试
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe -m pytest -q
```

## 目录结构（8 大正交模块）

| 目录 | 定位 | 当前状态 |
| :--- | :--- | :--- |
| `00-console/` | **总控制台**：长期目标、`PROFILE.md`（共享上下文）、每日/每周复盘、架构决策（ADR） | ✅ 已启用 |
| `01-learning/` | **学习执行中心**：Python 工程化（Week 1–4 全套可运行代码）、算法模板、英语与进阶路线 | ✅ 已上线 |
| `02-knowledge/` | **长期知识库**：6 篇核心技术卡片（Python 工程、FastAPI、RAG 与 Tool Calling） | ✅ 已上线 |
| `03-assistants/` | **AI 助手中心**：全部 6 大专业 AI 助手 Prompt（均共享 `PROFILE.md` 上下文） | ✅ 全部就绪（6/6） |
| `04-planning/` | **大学成长规划**：大厂岗位能力差距矩阵、学期目标、竞赛科研与求职 | ✅ 已上线 |
| `05-projects/` | **作品集文档中心**：4 大核心项目立项标准、技术路线与独立仓库规划 | ✅ 已上线 |
| `06-automation/` | **自动化中心**：安全本地 CLI（`daily-init`、`weekly-summary`、`kb-search` + `--dry-run`） | ✅ V3.0 已启用 |
| `07-platform/` | **Web 工作台与 Agent 引擎**：FastAPI 后端 + 4 页签工作台 + 双模 Tool-Calling Agent | ✅ 已可运行 |

## 核心文档导航

- 平台使用与二次开发完全指南：[LEARNING_GUIDE.md](./LEARNING_GUIDE.md)
- 共享个人上下文快照：[00-console/PROFILE.md](./00-console/PROFILE.md)
- 12 个月阶段目标：[00-console/long-term-goals.md](./00-console/long-term-goals.md)
- 架构决策记录：[00-console/adr-001-architecture.md](./00-console/adr-001-architecture.md) ｜ [adr-002-platform-scaffold.md](./00-console/adr-002-platform-scaffold.md)
- 今日任务清单：[00-console/daily-tasks.md](./00-console/daily-tasks.md)

## 使用红线

1. **安全第一**：严禁将任何 API Key、Token、密码、个人隐私证件号提交到本仓库（`.env` 与 `logs/` 已隔离）。
2. **拒绝静默高危操作**：自动化与 Agent 写操作必须具备 `--dry-run` 预览、审计日志或人工确认。
3. **版本规范**：每次二次开发修改后先跑 `ruff check .` 与 `pytest`，再规范提交并 `git push`。
