# Python 工程化 Week 4 实验手册：`httpx`、超时退避重试与 `ruff`

> **前置必读**：先精读 [第 5 课：HTTP 协议常识、超时退避重试与 `ruff` 代码规范](../../../02-knowledge/python-http-retry-and-ruff.md)。

---

## 一、源码逐文件导读

按“异常 → 传输客户端 → 业务封装 → 离线测试”的顺序打开 `week04/http_toolkit/`：

1. **[exceptions.py](./http_toolkit/exceptions.py)**
   - 仔细区分两个异常：`RetryExhaustedError`（可重试错误用尽次数） vs `ClientRequestError`（4xx 立即失败，顺带把 `status_code` 存成属性方便上层判断）。
2. **[client.py](./http_toolkit/client.py)**
   - 看 `RetryPolicy.delay_for(attempt)` 如何算出指数退避等待时间。
   - 看 `JsonHttpClient.__enter__` / `__exit__` 如何实现 `with JsonHttpClient(...) as client:` 上下文管理器（保证用完自动关连接）。
   - 重点精读 `get_json()` 的 `for attempt in range(1, policy.max_attempts + 1):` 循环：看清楚 `try ... except httpx.TransportError ... else:` 的结构（为什么用 `else`？因为只有在网络没异常、真正收到 `response` 时才检查状态码！）。
3. **[github.py](./http_toolkit/github.py)**
   - 看 `RepoSummary.from_api(data)` 如何把乱糟糟的外部 API 字典转换成干净、带类型校验的内部对象（防止 GitHub 某天改字段名导致下游全炸）。
4. **[test_http_toolkit.py](./tests/test_http_toolkit.py)**
   - 重点看 `make_client()` 如何同时注入 `httpx.MockTransport(handler)` 和 `sleep_func=sleeps.append`。

---

## 二、终端动手实验清单（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 实验 1：联网查询两个知名开源仓库，开启 INFO 日志观察真实 HTTP 请求与状态码
.\.venv\Scripts\python.exe 01-learning/python-engineering/week04/main.py python/cpython fastapi/fastapi --log-level INFO

# 实验 2：故意查一个不存在的仓库，观察“遇到 404 立即失败、零次重试”的日志
.\.venv\Scripts\python.exe 01-learning/python-engineering/week04/main.py fastapi/this-repo-definitely-does-not-exist --log-level INFO

# 实验 3：运行离线单元测试，体会 MockTransport 0.1 秒测完所有重试与超时分支
.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week04/tests

# 实验 4：运行 ruff 全仓代码体检
.\.venv\Scripts\ruff.exe check .
```

---

## 三、小步微改练手题

**任务目标**：现在 `JsonHttpClient` 只支持 `get_json()`（查数据）。在未来的 V3/V4 阶段调用大模型 API 时，几乎全都要用 **`POST` 请求**把对话 JSON 发过去！
1. **挑战**：参考 `get_json()`，给 [client.py](./http_toolkit/client.py) 加上一个 `post_json(self, url: str, *, payload: dict[str, Any]) -> Any` 方法（进阶要求：把 `get_json` 和 `post_json` 公共的重试循环抽成一个私有方法 `_request_json(self, method: str, url: str, ...)`，不写重复代码！）。
2. **测试**：在 [test_http_toolkit.py](./tests/test_http_toolkit.py) 新增一条测试验证 `post_json` 能正确把 JSON 发送给 `MockTransport` 并处理 503 重试。
3. **验收**：`ruff check .` 零错误且 `pytest` 全绿！
