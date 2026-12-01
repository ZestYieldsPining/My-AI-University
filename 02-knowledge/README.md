# 02 - 长期知识库（Knowledge）

> **给大一新生的阅读建议**：本目录是一套**从零基础工程常识到 AI Agent 原理的循序渐进讲义**。每课均包含“大白话原理 + 课堂 vs 工程对比 + 源码导读 + 交互式自测题”。

## 必修课程体系（建议按序号顺序精读）

### 一、大一新生工程启蒙（先读这两课！）
- **第 0 课**：[00-freshman-cs-survival-guide.md](./00-freshman-cs-survival-guide.md) — 终端与工作目录（CWD）、环境变量与 `PATH`、进程/退出码/`stdout`/`stderr`、`127.0.0.1:8000` 与编码 UTF-8
- **第 1 课**：[01-git-and-github-complete-guide.md](./01-git-and-github-complete-guide.md) — Git 四大区域模型、日常 8 条高频命令、悔棋救命指令与 `.gitignore` 安全防线

### 二、Python 工程化核心讲义（搭配 `01-learning/python-engineering/` 源码）
- **第 2 课**：[python-engineering-basics.md](./python-engineering-basics.md) — 虚拟环境隔离、现代类型注解、`@dataclass(frozen=True)`、`pathlib` 与 `pytest`
- **第 3 课**：[python-oop-and-packages.md](./python-oop-and-packages.md) — 函数 vs 类、标准包与 `__all__`、组合优于继承、自定义异常链
- **第 4 课**：[python-json-logging-cli-config.md](./python-json-logging-cli-config.md) — JSON 坑点、`logging` 分流、`12-Factor` 配置优先级、`argparse` 与防覆盖保护
- **第 5 课**：[python-http-retry-and-ruff.md](./python-http-retry-and-ruff.md) — HTTP 状态码、超时、指数退避重试、`MockTransport` 离线测试与 `ruff`

### 三、后端服务与 AI Agent 原理（搭配 `07-platform/` 源码）
- **第 6 课**：[fastapi-and-rest-design.md](./fastapi-and-rest-design.md) — 请求生命周期、路由与业务分层、路径穿越安全防线与 `TestClient`
- **第 7 课**：[rag-and-tool-calling-basics.md](./rag-and-tool-calling-basics.md) — 大模型无状态本质、Tool Calling 两轮闭环、RAG 流水线与安全护栏
