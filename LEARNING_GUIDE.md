# My-AI-University 2.0 平台使用、跟学与二次开发完全指南（大一新生版）

> **写给大一的你**：别被仓库里几十个文件吓到！你不需要一天之内看懂所有代码。把它当成一本**“能跑起来的活教材 + 你的个人工作台”**，按下面节奏每周推进一点就够了。

---

## 一、30 秒启动平台（Windows PowerShell，位于 `d:\My-aiiuniversity`）

### 1. 启动本地 Web 工作台（推荐日常打开）
```powershell
.\.venv\Scripts\python.exe 07-platform/run.py
```
启动后浏览器打开：**`http://127.0.0.1:8000`**
- **总控看板**：查看进度，直接勾选/取消今日任务。
- **知识与文档库**：现已升级为**排版阅读模式**（含代码高亮框、表格与可折叠自测题 `<details>`），直接在这里读第 0–7 课讲义比翻文件夹更爽！
- **六大 AI 助手台**：一键复制「最新 `PROFILE.md` + 助手 `System Prompt`」到 Gemini Pro 或 ChatGPT。
- **Agent 实验室**：实时提问并观察右侧的 Tool Calling 工具调用轨迹。

### 2. 日常自动化命令行（`06-automation/`）
```powershell
# 检索全仓笔记
.\.venv\Scripts\python.exe 06-automation/run.py kb-search "指数退避"

# 每日开工：先试运行预览，再幂等创建今日任务区块
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --dry-run
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --log-file logs/automation.log

# 每周日晚：汇总本周数据草稿
.\.venv\Scripts\python.exe 06-automation/run.py weekly-summary --period 2026-W49
```

### 3. 每次改完代码必跑的两条体检命令
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 二、大一零压力每周课余时间表（每周仅需 5–7 小时，绝不伤校内绩点）

| 时段 | 做什么 | 时长建议 |
| :--- | :--- | :---: |
| **每天碎片时间** | 手机上向“英语与成长教练”发 `今日英语` 或用语音练 3 句口语，挑 3 个词记进 [daily-log.md](./01-learning/english/daily-log.md) | 15–20 分钟/天 |
| **周二 / 周四晚** | 精读 `02-knowledge/` 里的 **1 课讲义** + 对照对应周次的 **实验手册** 敲命令、做小步微改 | 1.5 小时 × 2 次 |
| **周六上午** | 在 [dsa-roadmap.md](./01-learning/dsa/dsa-roadmap.md) 推进 **2–3 道高频算法题** | 1.5–2 小时 |
| **周日晚** | 跑一次 `weekly-summary` 做 15 分钟复盘，更新 `PROFILE.md` 并 `git push` | 20 分钟 |
| **期末考前两周** | **暂停一切新功能开发，专心复习校内专业课与高数，仅保留每天 15 分钟英语！** | 期末保 GPA 第一 |

---

## 三、从零到精通的源码跟学路线（强烈建议按顺序读！）

| 顺序 | 先读讲义（`02-knowledge/`） | 再做实验与读源码 | 这一站你将收获 |
| :---: | :--- | :--- | :--- |
| **第 0 站** | [00-freshman-cs-survival-guide.md](./02-knowledge/00-freshman-cs-survival-guide.md) | 按文中说明体验 PowerShell 与 `127.0.0.1:8000` | 彻底搞懂 CWD、PATH、退出码、`stdout/stderr`、端口与 UTF-8 |
| **第 1 站** | [01-git-and-github-complete-guide.md](./02-knowledge/01-git-and-github-complete-guide.md) | 在 PowerShell 亲手跑通 `status / diff / add / commit / push` | 掌握 Git 四大区域模型、`.gitignore` 与悔棋救命命令 |
| **第 2 站** | [python-engineering-basics.md](./02-knowledge/python-engineering-basics.md) | [week01-plan.md](./01-learning/python-engineering/week01-plan.md) | 从写单文件脚本跨入虚拟环境、`dataclass`、`pathlib` 与 `pytest` |
| **第 3 站** | [python-oop-and-packages.md](./02-knowledge/python-oop-and-packages.md) | [week02-plan.md](./01-learning/python-engineering/week02/week02-plan.md) | 掌握面向对象组合思维、标准包结构与自定义异常链 |
| **第 4 站** | [python-json-logging-cli-config.md](./02-knowledge/python-json-logging-cli-config.md) | [week03-plan.md](./01-learning/python-engineering/week03/week03-plan.md) | 学会 `json`、`logging` 分流、`.env` 配置优先级与防覆盖护栏 |
| **第 5 站** | [python-http-retry-and-ruff.md](./02-knowledge/python-http-retry-and-ruff.md) | [week04-plan.md](./01-learning/python-engineering/week04/week04-plan.md) | 搞懂 HTTP 状态码、指数退避重试、`MockTransport` 与 `ruff` |
| **第 6 站** | [fastapi-and-rest-design.md](./02-knowledge/fastapi-and-rest-design.md) | [07-platform/app/main.py](./07-platform/app/main.py) & [services.py](./07-platform/app/services.py) | 看懂浏览器请求如何穿透路由、Pydantic 校验、安全防线与业务层 |
| **第 7 站** | [rag-and-tool-calling-basics.md](./02-knowledge/rag-and-tool-calling-basics.md) | [07-platform/app/agent.py](./07-platform/app/agent.py) | 彻底破除对 AI Agent 的神秘感，看透 Tool Calling 循环 |

---

## 四、留给你亲手完成的 5 个二次开发里程碑

1. **热身微改（大一上 / 寒假）**：完成 Week 1–4 实验室里的 4 个小步微改题，以及 [patterns.py](./01-learning/dsa/patterns.py) 里留空的 `top_k_frequent` 和 `merge_intervals`。
2. **点亮真实大模型（大一寒假）**：复制 `07-platform/.env.example` 为 `.env` 填入兼容 API Key，让平台 Agent 进入 `llm` 真推理模式。
3. **带人工确认的写工具（大一下）**：给 [agent.py](./07-platform/app/agent.py) 增加“向今日任务追加待办”的工具，设计“先预览、用户确认后再写盘”的护栏。
4. **RAG 向量升级（大一暑假）**：用 Markdown 切片 + Embedding + `pgvector` 升级知识库检索，并做 20 题离线评估对比。
5. **Next.js + TypeScript 全栈独立软件（大二上）**：参考 [fullstack-roadmap.md](./01-learning/fullstack-roadmap.md) 和 [four-year-roadmap.md](./04-planning/four-year-roadmap.md)，打造属于你自己的硬核大厂级作品集。
