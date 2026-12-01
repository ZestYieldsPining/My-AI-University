# FastAPI 与 REST API 分层设计（知识卡片）

> 对应平台源码：[07-platform/app/main.py](../07-platform/app/main.py) ｜ [services.py](../07-platform/app/services.py) ｜ [test_platform_api.py](../07-platform/tests/test_platform_api.py)

## 1. 路由层与业务层必须分离
- **反面教材**：把文件读写、数据库 SQL、业务规则全塞在 `@app.get(...)` 路由函数里，导致代码无法复用，也极难做单元测试。
- **工程标准**：
  - `main.py`（路由层）：只负责接收 HTTP 请求、用 `Pydantic BaseModel` 校验入参、调用服务层、把业务异常转成准确的 HTTP 状态码（`400`/`403`/`404`）。
  - `services.py`（服务层）：纯 Python 逻辑，不依赖 FastAPI `Request` 对象，既能被 HTTP 接口调用，也能被 CLI 或 Agent 工具直接复用。

## 2. 常见 HTTP 状态码语义约定
- `200 OK`：查询或常规操作成功。
- `400 Bad Request`：业务参数合法性不满足（如传入了非任务行号）。
- `403 Forbidden`：越权访问（如路径穿越尝试读取 `.git/` 或仓库外文件）。
- `404 Not Found`：资源不存在。
- `422 Unprocessable Entity`：FastAPI + Pydantic 自动拦截的类型/字段校验失败。

## 3. 文件路径参数的安全底线（防路径穿越）
- 凡是接收用户传入的 `path` 查询参数，必须先用 `(repo_root / rel_path).resolve()` 规范化，再用 `resolved.is_relative_to(repo_root.resolve())` 校验，并拒绝 `.git`、`.venv` 等敏感目录。

## 4. 工厂函数 `create_app()` 与 `TestClient`
- 使用 `create_app(repo_root=...)` 工厂函数创建 FastAPI 实例，在单元测试中可以传入 `tmp_path` 隔离真实仓库，配合 `fastapi.testclient.TestClient` 毫秒级测完所有接口。
