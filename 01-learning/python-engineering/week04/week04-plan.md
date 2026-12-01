# Python 工程化 Week 4 实战计划：`httpx`、超时与重试、`ruff` 代码规范

- **演进目标**：编写可复用的 `http_toolkit` 包——一个带**超时、指数退避重试、日志、令牌安全读取**的 JSON HTTP 客户端，并用它查询 GitHub 公开仓库概况。这是 V3.0 调用大模型 API 的直接前置能力。
- **工程收尾**：引入 `ruff` 统一代码风格，新增仓库级 `pyproject.toml` 与 `requirements-dev.txt`。

## 核心工程能力对照

| 工程能力 | 对应文件 | 解决的实际问题 |
| :--- | :--- | :--- |
| **超时与指数退避重试** | `http_toolkit/client.py` | 网络抖动、429 限流、5xx 自动重试；4xx 立即失败不浪费配额 |
| **可测试的网络代码** | `tests/test_http_toolkit.py` | `httpx.MockTransport` 模拟服务端 + 注入 `sleep_func`，测试零网络、零等待 |
| **业务层与传输层分离** | `http_toolkit/github.py` | `client.py` 只管“可靠发请求”，`github.py` 只管“数据结构与校验” |
| **密钥安全** | `build_auth_headers()` | 令牌只从环境变量 `GITHUB_TOKEN` 读取，绝不硬编码 |
| **代码规范自动化** | `pyproject.toml` | `ruff check .` 一条命令完成风格、导入排序、常见 Bug 模式检查 |

## 常用命令（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 重建开发依赖（换电脑或删除 .venv 后使用）
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 查询 GitHub 公开仓库
.\.venv\Scripts\python.exe 01-learning/python-engineering/week04/main.py fastapi/fastapi python/cpython

# 代码规范检查 / 自动修复
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe check . --fix

# 运行全部单元测试（pyproject.toml 已配置 testpaths）
.\.venv\Scripts\python.exe -m pytest -q
```

## 本周真实验收记录（2026-12-01）

- `ruff` 首次检查前 4 周代码发现 **12 个问题**（导入未排序、过时写法、嵌套 `with`、超长行），自动修复 8 个，手动修复 4 个 → `All checks passed!`
- 全仓单元测试：**22 passed**
- 真实网络：`fastapi/fastapi` 返回 200 成功；私有仓库未带令牌返回 404 → **立即失败、零重试**（符合设计）
