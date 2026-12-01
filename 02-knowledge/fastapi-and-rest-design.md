# 第 6 课：FastAPI 与 REST API 分层架构（`07-platform` 后端精读讲义）

> **本课对应源码**：[07-platform/app/main.py](../07-platform/app/main.py) ｜ [services.py](../07-platform/app/services.py) ｜ [test_platform_api.py](../07-platform/tests/test_platform_api.py)  
> **阅读目标**：彻底搞懂“浏览器点一下网页按钮，后端 Python 是怎么安全收到请求、改写文件并把结果传回来的”。

---

## 1. 一次网页点击背后发生了什么？（完整生命全周期）

当你在 `http://127.0.0.1:8000` 的“总控看板”里勾选一条任务复选框时，发生了下面这 6 步：

```text
  [浏览器 app.js]
       |  1. fetch("/api/tasks/toggle", { method: "POST", body: '{"line_number": 9}' })
       v
  [uvicorn 服务器]  (监听本机 8000 端口，把 HTTP 报文翻译给 Python)
       v
  [FastAPI main.py] 2. Pydantic 自动校验：line_number 必须是 >= 1 的整数！否则直接拦截返回 422
       v
  [services.py]     3. toggle_daily_task() 读取 daily-tasks.md，把 - [ ] 改为 - [x] 并写 logs/platform.log
       v
  [FastAPI main.py] 4. 把返回的 Python dict 自动转成 JSON，附带 HTTP 200 返回
       v
  [浏览器 app.js]   5. 收到 JSON，刷新页面完成率进度条！
```

---

## 2. 为什么不能把所有代码都写在 `@app.get(...)` 里面？

### ❌ 常见新手写法（路由与业务混成一团）
很多入门教程教你直接在路由函数里打开文件、写几十行 `if/else` 逻辑。缺点是：**明天你的 CLI 工具或 AI Agent 想复用“统计任务进度”这个功能时，根本没法调用一个带着 HTTP 壳子的路由函数！**

### ✅ 平台工程写法（`main.py` 与 `services.py` 严格分层）
1. **路由层（[main.py](../07-platform/app/main.py)）只做 3 件事**：
   - 声明路径与方法（如 `@application.post("/api/tasks/toggle")`）
   - 用 `Pydantic BaseModel` 定义入参格式（`ToggleTaskRequest`）
   - 调用 `services.py`，并把 Python 业务异常翻译成标准的 HTTP 状态码：
     - `FileNotFoundError` → `HTTP 404`（文件不存在）
     - `PermissionError` → `HTTP 403`（越权禁止访问）
     - `ValueError` → `HTTP 400`（参数逻辑不合法，比如行号不是任务行）
2. **服务层（[services.py](../07-platform/app/services.py)）**：
   - 完全不知道 FastAPI 的存在！它只接收 `Path` 和普通参数、返回 `dict` 或抛标准异常。所以 **`07-platform/app/agent.py` 里的 Agent 工具可以直接复用 `get_overview_data` 和 `search_docs`，一行重复逻辑都没有！**

---

## 3. 安全核心课：什么是“路径穿越攻击（Path Traversal）”？

在 `GET /api/document?path=02-knowledge/retry.md` 这个接口里，文件路径是前端传过来的。

**如果有人恶意发一个请求：`GET /api/document?path=../../Windows/System32/drivers/etc/hosts` 或者 `path=.git/config`，会发生什么？**
如果不做校验，你的 Python 后端就会傻傻地顺着 `..` 跳出项目文件夹，把你电脑上的私密文件全读出来发给请求方！这就是大名鼎鼎的高危漏洞——**路径穿越**。

### 看看 `services.py` 是怎么 4 步死守底线的
```python
resolved_root = repo_root.resolve()                 # 1. 把项目根目录变成真实绝对路径
candidate = (resolved_root / cleaned).resolve()     # 2. 消解掉所有 ../ 后算出目标真实路径

if not candidate.is_relative_to(resolved_root):     # 3. 检查它是否还在项目根目录下！
    raise PermissionError("拒绝访问工作区目录之外的路径")
if _is_ignored(rel) or any(part.startswith(".") for part in rel.parts[:-1]):
    raise PermissionError("拒绝访问受保护或隐藏目录中的文件")  # 4. 禁止读 .git / .venv
if candidate.suffix.lower() != ".md":
    raise PermissionError("仅允许读取 Markdown (.md) 文档")   # 5. 白名单限制后缀
```
每一条白名单和边界校验，都在 [test_platform_api.py](../07-platform/tests/test_platform_api.py) 里有对应的 `assert ... status_code == 403` 自动化测试护航。

---

## 4. `create_app()` 工厂函数与 `TestClient` 离线测试

注意看 `main.py` 并不是一上来就写死 `app = FastAPI()`，而是写了一个 `def create_app(repo_root: Path | None = None) -> FastAPI:` 工厂函数。
- **平时运行**：传默认值，指向你真实的 `d:\My-aiiuniversity`。
- **跑 `pytest` 时**：`TestClient(create_app(tmp_path))` 传入一个临时假目录！这样即使测试里疯狂调 `POST /api/tasks/toggle` 改写任务状态，**也绝不会改乱你真实的 `daily-tasks.md`**，而且不用启动 `uvicorn` 服务器就能在毫秒内跑完所有 HTTP 接口测试！

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么在 `read_workspace_doc()` 中，要把用户输入路径 `.resolve()` 之后再用 `is_relative_to()` 检查，而不能只用 `".." not in path` 判断？</summary>

**答案与解析**：  
仅检查字符串里有没有 `".."` 很容易被 URL 编码、符号链接（Symlink）或反斜杠混用绕过。先通过 `.resolve()` 把路径彻底标准化为操作系统的真实绝对路径，再用 `is_relative_to(resolved_root)` 验证边界，才是最可靠的安全防线。
</details>

<details>
<summary>自测题 2：在 `main.py` 中，如果前端发给 `POST /api/tasks/toggle` 的 JSON 是 `{"line_number": -5}` 或 `{"line_number": "abc"}`，会触发你的业务代码还是 Pydantic？返回什么状态码？</summary>

**答案与解析**：  
在 `ToggleTaskRequest` 中已经定义了 `line_number: int = Field(..., ge=1)`。FastAPI 会在进入函数体之前就通过 Pydantic 自动拦截并返回 **`422 Unprocessable Entity`**，根本不会执行到你的 `services.py`。
</details>

<details>
<summary>自测题 3：为什么 `services.py` 不直接导入 `HTTPException` 抛出，而是抛出标准 `PermissionError` / `ValueError`，再由 `main.py` 转换？</summary>

**答案与解析**：  
因为 `services.py` 属于纯业务层，不仅给 Web API 用，也会被 `agent.py` 或未来的 CLI 工具调用。如果业务层直接抛 HTTP 异常，非 Web 的调用方就无法自然处理，这就是经典的分层解耦思想。
</details>
