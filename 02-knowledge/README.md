# 02 - 长期知识库（Knowledge）

用于沉淀**经过消化、可长期复用的知识卡片、原理总结、排错手册与论文阅读笔记**（同时也是未来 RAG 知识库的核心语料）。

## 已沉淀知识卡片

### Python 工程化系列
1. [python-engineering-basics.md](./python-engineering-basics.md) — 虚拟环境、`@dataclass(frozen=True)`、`pathlib`、`pytest`
2. [python-oop-and-packages.md](./python-oop-and-packages.md) — 标准包、`__all__`、自定义异常链、组合优于继承
3. [python-json-logging-cli-config.md](./python-json-logging-cli-config.md) — 12-Factor 配置、`stderr` 日志分离、JSON 与防覆盖保护
4. [python-http-retry-and-ruff.md](./python-http-retry-and-ruff.md) — 请求超时、指数退避、`MockTransport` 与 `ruff`

### 后端与 AI Agent 核心原理
5. [fastapi-and-rest-design.md](./fastapi-and-rest-design.md) — FastAPI 分层架构、HTTP 状态码、防路径穿越与 `TestClient`
6. [rag-and-tool-calling-basics.md](./rag-and-tool-calling-basics.md) — Tool Calling 闭环、RAG 流水线与 Agent 安全护栏
