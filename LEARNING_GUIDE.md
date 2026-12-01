# My-AI-University 2.0 平台使用、源码跟学与二次开发指南

> **平台已经完整建成并可运行！**  
> 本指南帮你做三件事：**1）今天就能把平台用起来**；**2）按由浅入深顺序读懂整套源码**；**3）按 5 个里程碑自己动手扩展平台**。

---

## 一、常用启动与日常命令（Windows PowerShell，位于 `d:\My-aiiuniversity`）

### 1. 启动本地 Web 工作台（推荐日常打开）
```powershell
.\.venv\Scripts\python.exe 07-platform/run.py
```
启动后浏览器访问：**`http://127.0.0.1:8000`**（API 文档在 `http://127.0.0.1:8000/docs`）。
- **总控看板**：查看全仓完成率，直接勾选/取消今日任务。
- **知识与文档库**：全文搜索并阅读全仓所有 Markdown 笔记。
- **六大 AI 助手台**：一键复制「最新 `PROFILE.md` + 助手 `System Prompt`」到 Gemini Pro / ChatGPT。
- **Agent 实验室**：实时提问并观察右侧的 **Tool Calling 调用轨迹**。

### 2. 使用本地安全自动化工具（`06-automation/`）
```powershell
# 检索全仓笔记
.\.venv\Scripts\python.exe 06-automation/run.py kb-search "指数退避"

# 每日开工：先预览，再幂等生成当日任务区块
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --dry-run
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --log-file logs/automation.log

# 每周复盘：自动汇总全仓数据生成周报草稿
.\.venv\Scripts\python.exe 06-automation/run.py weekly-summary --period 2026-W49
```

### 3. 工程质量自检（每次改完代码必跑）
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 二、建议的每日与每周使用节奏

- **每天开工（2 分钟）**：运行 `daily-init` 或打开 Web 工作台查看今日核心任务（不超过 3 项）。
- **每天英语（15–30 分钟）**：在“六大 AI 助手台”一键复制「英语与成长教练」，向它发 `今日英语`，把 3 个表达记录到 [daily-log.md](./01-learning/english/daily-log.md)。
- **每周日晚（15 分钟）**：运行 `weekly-summary` 生成数据快照，向“英语与成长教练”发 `每周复盘`，更新 [PROFILE.md](./00-console/PROFILE.md) 后 `git push` 备份到 GitHub。

---

## 三、源码跟学路线（6 站由浅入深）

建议边用 Typora 看对应的 `02-knowledge/` 知识卡片，边逐行精读以下真实代码：

1. **第 1 站（单文件工程规范）**：[week01/task_stats.py](./01-learning/python-engineering/week01/task_stats.py) → 学 `pathlib`、`@dataclass(frozen=True)`、逻辑与 I/O 分离、`pytest` 的 `tmp_path`。
2. **第 2 站（OOP 与标准包）**：[week02/task_tracker/](./01-learning/python-engineering/week02/task_tracker/__init__.py) → 学 `__all__`、自定义异常层次、依赖注入。
3. **第 3 站（配置、日志与安全写入）**：[week03/task_cli/](./01-learning/python-engineering/week03/task_cli/__init__.py) → 学 12-Factor 配置优先级、`stderr` 日志分离、`--dry-run` 防覆盖保护。
4. **第 4 站（网络请求与重试）**：[week04/http_toolkit/](./01-learning/python-engineering/week04/http_toolkit/__init__.py) → 学超时控制、指数退避、4xx 不重试、`MockTransport` 离线测试。
5. **第 5 站（FastAPI 服务分层）**：[07-platform/app/services.py](./07-platform/app/services.py) & [main.py](./07-platform/app/main.py) → 学 Pydantic 校验、路由/业务解耦、路径穿越防御、`TestClient`。
6. **第 6 站（Personal AI Agent 引擎）**：[07-platform/app/agent.py](./07-platform/app/agent.py) → 学 Tool JSON Schema、多轮 Tool-Calling 循环与最大步数保护。

---

## 四、留给你亲手开发的 5 个二次开发里程碑

平台脚手架已经搭好，下面这 5 项升级**刻意留给你自己动手攻克**（每完成一项都足够写进简历）：

1. **练手热身（Week 1–2 消化）**：在 [patterns.py](./01-learning/dsa/patterns.py) 亲手实现预留的 `top_k_frequent` 与 `merge_intervals`，并在 `test_patterns.py` 补充测试通过 `pytest`。
2. **点亮真实大模型（V3.5）**：复制 `07-platform/.env.example` 为 `.env`，填入你自己的兼容 API Key，让平台 Agent 从 `local-tools` 升级为 `llm` 真推理。
3. **打造带“人工确认”的写工具（V4.0）**：参考 [agent.py](./07-platform/app/agent.py)，为 Agent 新增“添加今日任务”工具，并实现两阶段确认机制（先返回待确认预览，用户点确认后才写磁盘）。
4. **知识库 RAG 向量升级（V4.5）**：引入 Markdown 按标题切片与 Embedding 向量检索（或 PostgreSQL + `pgvector`），替换当前的子串关键词搜索，并在回答中标注引用来源。
5. **PostgreSQL + Next.js 独立全栈化（V5.0）**：按照 [fullstack-roadmap.md](./01-learning/fullstack-roadmap.md) 和 [portfolio-roadmap.md](./05-projects/portfolio-roadmap.md)，用 TypeScript + React + Next.js 打造支持流式输出（SSE）的独立软件版本。
