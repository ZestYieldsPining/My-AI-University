# HTTP 请求、超时重试与代码规范（Week 4 知识卡片）

> 对应实战代码：[week04/http_toolkit/](../01-learning/python-engineering/week04/http_toolkit/) ｜ 单元测试：[test_http_toolkit.py](../01-learning/python-engineering/week04/tests/test_http_toolkit.py)

## 1. 永远设置超时
- 没有超时的网络请求可能永远挂起，拖垮整个自动化流程或 Agent。
- `httpx.Client(timeout=10.0)` 显式声明；`httpx.TimeoutException` 属于 `httpx.TransportError`，可统一捕获。

## 2. 只重试“可能自愈”的错误
| 错误类型 | 是否重试 | 原因 |
| :--- | :---: | :--- |
| 网络异常 / 超时 | ✅ | 网络抖动通常是暂时的 |
| `429 Too Many Requests` | ✅ | 限流，等一会儿就恢复 |
| `500/502/503/504` | ✅ | 服务端临时故障 |
| `400/401/403/404` | ❌ | 请求本身错了，重试 100 次也不会成功 |

- **指数退避**：等待 `base × 2^(n-1)` 秒并封顶，避免失败时疯狂轰炸服务器。
- 这套规则在 V3.0 调用大模型 API 时会直接复用（LLM API 的 429 限流非常常见）。

## 3. 网络代码怎么测？
- **不要在单元测试里访问真实网络**：慢、不稳定、可能消耗配额。
- `httpx.MockTransport(handler)` 让你用一个普通函数伪造服务端响应。
- 把 `time.sleep` 抽成可注入参数 `sleep_func`，测试时传 `list.append` 记录等待时长，实现“零等待验证退避逻辑”。

## 4. `ruff`：一条命令守住代码规范
- `ruff check .` 检查风格、导入排序（`I`）、常见 Bug 模式（`B`）、过时写法（`UP`）、可简化写法（`SIM`）。
- `ruff check . --fix` 自动修复安全可修项；剩余问题手动修。
- 配置集中在 `pyproject.toml`，养成“提交前先 `ruff check` + `pytest`”的习惯。
