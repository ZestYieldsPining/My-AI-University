# ADR-002：采用“完整脚手架平台 + 源码跟学与二次开发”建设模式

- **日期**：2026-12-01
- **状态**：已确认并执行

## 背景

在完成 V1.0 知识库底座与 Python 工程化 Week 1–4 后，用户提出希望由架构师先把完整的“个人 AI 大学平台”（含学习体系、6 大助手、安全自动化与本地 Web 工作台）搭建成型，再由用户依托这套真实可运行的平台逐步学习、消化，并在后续亲自完成二次开发与独立产品扩展。

## 最终决策

1. **新增 `07-platform/` 作为本地 Web 工作台与 Agent 原型入口**（共 8 个一级目录 `00`–`07`）：
   - 后端采用 `FastAPI + Pydantic + httpx + uvicorn`，前端采用零构建依赖的原生模块化 `HTML/CSS/JS`，确保在任意 Windows 环境下打开即用。
   - **安全与权限边界**：Web 服务仅绑定 `127.0.0.1`；文档读取接口强制 `is_relative_to(repo_root)` 防路径穿越；任务状态切换写入 `logs/platform.log` 审计日志。
2. **Agent 引擎采用双模设计（`local-tools` 离线可用 + `llm` 在线 Tool Calling）**：
   - 未配置 `LLM_API_KEY` 时，自动运行离线意图路由 + 真实本地只读工具，并在界面展示完整 Tool Call 调用轨迹。
   - 配置 `LLM_API_KEY` 后，无缝切换为 OpenAI 兼容接口多轮 Tool Calling。
3. **保留“用户亲手开发空间”**：
   - 算法模块 `01-learning/dsa/patterns.py` 预留 2 道待实现练习；
   - `LEARNING_GUIDE.md` 明确规划 5 个二次开发里程碑（接真实 LLM、带人工确认的写工具、混合检索 RAG、PostgreSQL 持久化、Next.js 前端升级），留给用户亲手攻克。
