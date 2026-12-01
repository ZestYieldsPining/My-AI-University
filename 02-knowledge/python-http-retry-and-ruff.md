# 第 5 课：HTTP 协议常识、超时退避重试与 `ruff` 代码规范（Week 4 深度讲义）

> **本课对应源码**：[week04/http_toolkit/](../01-learning/python-engineering/week04/http_toolkit/__init__.py) ｜ [test_http_toolkit.py](../01-learning/python-engineering/week04/tests/test_http_toolkit.py)  
> **为什么这课是 AI 开发的咽喉？** 以后你调用 DeepSeek / Gemini / OpenAI 大模型 API，本质上全都是发 **HTTP 请求**。网络会卡死、API 会限流报错——不会写超时和重试，你的 Agent 随时会挂掉。

---

## 1. 五分钟看懂 HTTP 请求与响应（无需等大二学计网）

当你的 Python 代码向 GitHub 或大模型发一次请求，就像**寄一封标准挂号信**：

### 发出去的请求（Request）包含 4 样东西
1. **Method（动作）**：`GET`（我要查数据，如查仓库）、`POST`（我要交数据，如把聊天记录发给大模型）。
2. **URL（收件地址）**：例如 `https://api.github.com/repos/fastapi/fastapi`
3. **Headers（信封上的标签）**：
   - `User-Agent`：我是谁（很多网站拒绝没有名字的脚本）
   - `Accept: application/json`：请用 JSON 回复我
   - `Authorization: Bearer <TOKEN>`：我的通行证/密码（绝不写死在代码里！）
4. **Params / Body（信纸内容）**：`GET` 请求一般把搜索参数拼在网址问号后面（`?q=重试`）；`POST` 请求把大段 JSON 塞在信体 `json={...}` 里。

### 收回来的响应（Response）先看“状态码”
| 状态码 | 含义 | 生活类比 | 代码该怎么处理 |
| :--- | :--- | :--- | :--- |
| **`200 OK`** | 一切正常 | 门卫查验通过，把包裹给你 | 解析 JSON 返回结果 |
| **`400 / 404`** | 客户端参数错 / 地址不存在 | 你自己填错了收件人或敲错了门 | ❌ **立即报错，绝不重试！** |
| **`401 / 403`** | 没带钥匙 / 权限不够 | 没工牌被保安拦下 | ❌ **立即报错**，检查 API Key |
| **`429`** | 请求太快，被限流了 | 打电话占线，客服让你等会儿再打 | ✅ **等一会再重试！** |
| **`500 / 502 / 503`** | 对方服务器临时崩了/重启中 | 快递驿站临时停电 | ✅ **等一会再重试！** |

---

## 2. 课堂写法 vs 工程写法

### ❌ 大一常见爬虫/接口写法（3 个致命问题）
```python
import requests
data = requests.get("https://api.github.com/repos/fastapi/fastapi").json()  # 雷1：永远没超时，对方卡死你就永久卡死！
# 雷2：没检查状态码，对方返回 404 HTML 错误页，.json() 直接炸！
# 雷3：遇到网络抖动或 429 限流，直接崩溃退出，没有重试策略。
```

### ✅ 大厂工程写法（`http_toolkit/client.py` 做了这 4 件事）
1. **永远显式设置 `timeout=10.0`**：超过 10 秒没响应就主动放弃，绝不让程序变成僵尸一直挂着。
2. **用 `with JsonHttpClient(...) as client:` 管理连接**：底层会复用 TCP 连接（连接池更快），退出 `with` 代码块时自动关闭连接，不会内存泄漏。
3. **只重试“可能自愈”的错误（`429`、`5xx`、网络超时）**：用 `RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}` 精确控制；遇到 `404` 立即抛 `ClientRequestError`，不浪费时间也不多花 API 钱。
4. **指数退避（Exponential Backoff）**：
   - 第 1 次失败等 `0.5s` → 第 2 次失败等 `1.0s` → 第 3 次等 `2.0s`（封顶 `8.0s`）。
   - 为什么不 `while True` 死循环每秒狂连？因为对方本来就限流或过载了，狂连等于“帮倒忙搞垮服务器”，还会被永久封号！

---

## 3. 网络代码怎么写单元测试？（不联网也能 0.1 秒测完）

大一同学常疑惑：“我的函数要去访问 GitHub，难道每次跑 `pytest` 都要联网等好几秒、还要真的触发对方 503 错误吗？”

**答案：使用 `httpx.MockTransport` + 可注入的 `sleep_func`！**
看看 [test_http_toolkit.py](../01-learning/python-engineering/week04/tests/test_http_toolkit.py)：
1. `httpx.MockTransport(handler)` 允许你传一个普通 Python 函数当作“假服务器”：你想让它第 1、2 次返回 `503`，第 3 次返回 `200`，只需写 4 行 `if`！
2. 我们在 `JsonHttpClient.__init__` 预留了 `sleep_func` 参数：平时用真实 `time.sleep`；测试时传入 `sleeps.append`（把等待秒数记进列表而不真正睡觉）。于是“等待 `0.5s` 再等 `1.0s`”的逻辑 **0.001 秒就验证完了！**

---

## 4. `ruff`：全自动代码教练与洁癖守门员

以前写代码，格式乱不乱、导入有没有多余、写法是不是很老旧，全靠人眼看。大厂都在用 Rust 写的极速检查工具 **`ruff`**（配置在根目录 [pyproject.toml](../pyproject.toml)）：

- `E / W`：基础排版规范（比如单行不超过 100 字符，方便分屏阅读）
- `F`：找低级 Bug（定义了没用到的变量、导入了没用到的包）
- `I`：自动把 `import` 按“标准库 → 第三方库 → 本地包”排得整整齐齐
- `B`：抓常见隐蔽 Bug 写法
- `UP`：提醒你用 Python 3.13 现代写法（如用 `datetime.UTC` 替代旧式 `timezone.utc`）
- `SIM`：把冗余的嵌套 `with` 简化成一行

养成习惯：每次写完代码先跑 `.\.venv\Scripts\ruff.exe check . --fix` 再跑 `pytest`，代码瞬间有资深工程师的清爽感！

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么遇到 `404 Not Found` 或 `401 Unauthorized` 时，程序应该立刻报错而不能重试？</summary>

**答案与解析**：  
404 表示请求的资源路径本身不存在，401 表示身份令牌无效。这类客户端请求自身的错误，哪怕重试 100 次结果也还是失败，只会白白拖慢程序响应并消耗重试配额。只有网络抖动、超时、429 限流、5xx 服务端临时故障才值得重试。
</details>

<details>
<summary>自测题 2：在 `http_toolkit/github.py` 中，为什么 `build_auth_headers()` 要从环境变量 `GITHUB_TOKEN` 读取令牌，而不直接在函数里写 `token = "ghp_..."`？</summary>

**答案与解析**：  
硬编码密钥一旦执行 `git push`，就会永久留在 Git 历史记录中导致账号被盗刷。通过环境变量读取，代码可以放心地开源或共享，密钥只安全地留在运行机器本地。
</details>

<details>
<summary>自测题 3：为什么在单元测试里要通过 `httpx.MockTransport` 伪造服务端，而不在单测里直接请求真实的 `https://api.github.com`？</summary>

**答案与解析**：  
真实网络测试慢、受 Wi-Fi 和 GitHub 限流影响极易不稳定，而且无法按需稳定复现“连续两次 503 后第三次成功”或“读取超时”等边界场景。MockTransport 让测试在 0.1 秒内离线、确定地覆盖所有异常分支。
</details>
