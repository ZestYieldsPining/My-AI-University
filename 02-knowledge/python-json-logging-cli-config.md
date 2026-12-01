# 第 4 课：JSON 数据交换、标准日志、`.env` 配置与命令行开发（Week 3 深度讲义）

> **本课对应源码**：[week03/task_cli/](../01-learning/python-engineering/week03/task_cli/__init__.py) ｜ [test_task_cli.py](../01-learning/python-engineering/week03/tests/test_task_cli.py)  
> **解决的问题**：Week 2 的结果只能人眼在终端看；今天我们要让它变成**能导出 JSON 给别的程序读取、有标准日志可查、有安全配置、且写文件前会防误删**的专业命令行工具（CLI）。

---

## 1. JSON：不同程序与语言之间的“普通话”

Python 有 `dict`，C 语言有 `struct`，浏览器 JS 有 `Object`——它们内存格式互不兼容。**JSON（JavaScript Object Notation）就是一种纯文本通用格式**，前后端通信、大模型 API 返回、配置文件全靠它。

### Python 用 `json` 模块的 3 个高频坑
1. **中文乱码成 `\u4e2d\u6587`**：`json.dumps(data)` 默认 `ensure_ascii=True`，会把所有中文转成难读的转义码！写面向人类或笔记工具的 JSON 时，务必加上 **`ensure_ascii=False, indent=2`**。
2. **自定义对象不能直接转 JSON**：`json.dumps(FileTaskRecord(...))` 会报 `Object is not JSON serializable`。工程做法是在模型上写一个 `to_dict()` 方法，先把对象变成标准 `dict/list/str/int`，再序列化。
3. **时间戳格式**：不要存 `"今天下午"` 或 `"2026/12/1"`，统一用 **ISO-8601 标准格式**（如 `2026-12-01T20:36:57+08:00`），全世界所有语言和数据库都能无歧义解析。

---

## 2. 为什么大厂禁止用 `print()` 打调试日志？

### 课堂写法 vs 工程写法
- **❌ 课堂写法**：代码里写满 `print("到这一步了")`、`print("x=", x)`。项目上线时要么全删掉导致出事没线索，要么混在正式输出里把 JSON 搞坏。
- **✅ 工程写法（标准库 `logging`）**：
  1. **日志分级（由轻到重）**：
     `DEBUG`（详细调试细节） < `INFO`（关键正常流程，如“开始扫描”） < `WARNING`（需要注意但不影响运行） < `ERROR`（出错失败）。
     平时默认开 `WARNING` 保持清静；排错时只需加个参数 `--log-level INFO` 或 `DEBUG`，**一行代码都不用改**，细节全出来了！
  2. **流分离（`stdout` vs `stderr`）**：在 [logger.py](../01-learning/python-engineering/week03/task_cli/logger.py) 里，日志专门发往 `sys.stderr`，而 `--format json` 的纯净结果发往 `sys.stdout`。
  3. **多端同步**：同一个 `logger` 可以挂两个 `Handler`——一份打在终端屏幕，另一份自动追加进本地 `logs/run.log` 审计文件。

---

## 3. 12-Factor 配置优先级：`.env`、环境变量与 CLI 参数

写一个工具时，设置可能来自好几个地方。业内公认最合理的优先级顺序是（**越靠前越优先**）：

`命令行传参（--format json）`  >  `操作系统环境变量`  >  `本地 .env 文件`  >  `代码里的默认值`

- **为什么这样设计？**
  - 日常使用把偏好写进 `.env` 省得每次敲长命令；
  - 某一次临时想换格式，直接命令行加个 `--format json` 就能覆盖 `.env`；
  - 部署到服务器或 Docker 时，运维人员通过系统环境变量注入即可。
- **安全红线**：`.env` 必须被 `.gitignore` 屏蔽；仓库里只提交不含密钥的 [.env.example](../01-learning/python-engineering/week03/.env.example)。

---

## 4. `argparse` 命令行参数与安全写入护栏

### `argparse` 帮你自动搞定 3 件麻烦事
以前你可能用 `sys.argv[1]` 硬取参数，少传一个就 `IndexError` 崩溃。用标准库 `argparse`（见 [cli.py](../01-learning/python-engineering/week03/task_cli/cli.py)）：
1. 自动生成专业的 `--help` 说明书。
2. 用 `choices=("text", "json")` 自动拦住非法拼写，并退出码返回 `2`。
3. 用 `action="store_true"` 实现开关标志（比如 `--dry-run`、`--force`）。

### 自动化安全铁律：`--dry-run` + 防静默覆盖
看看 [reporter.py](../01-learning/python-engineering/week03/task_cli/reporter.py) 里的 `safe_write_report()`：
- **加了 `--dry-run`**：只打印“我准备写入哪、写多少字”，**绝不碰磁盘**，让你先检查再真正落盘。
- **目标文件已存在时**：如果不传 `--force`，直接抛出 `UnsafeOverwriteError` 拒绝覆盖！这是未来 V3/V4 自动化和 Agent 工具必须遵守的保命护栏。

---

## 5. 源码导读指引

打开 `week03/task_cli/`，重点对照学习：
1. [config.py](../01-learning/python-engineering/week03/task_cli/config.py) 的 `get_setting()` 如何实现三层优先级查找。
2. [logger.py](../01-learning/python-engineering/week03/task_cli/logger.py) 为什么在 `setup_logger()` 开头要先清理旧 `handler`（防止在多次调用或测试时同一条日志被打印两三遍）。
3. [test_task_cli.py](../01-learning/python-engineering/week03/tests/test_task_cli.py) 里如何用 `capsys` 分别捕获并验证 `captured.out`（纯 JSON）和 `captured.err`（INFO 日志）。

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么运行 `main.py --format json --log-level INFO` 时，日志能打印在屏幕上，但测试里的 `json.loads(captured.out)` 却能正常解析成功？</summary>

**答案与解析**：  
因为 `logger.py` 把日志流指向了 `sys.stderr`（标准错误流），而 `print(rendered)` 把 JSON 文本输出到了 `sys.stdout`（标准输出流）。两条管道彼此独立，所以 `stdout` 里永远是纯净合法的 JSON。
</details>

<details>
<summary>自测题 2：如果本地 `.env` 写了 `MYAIU_LOG_LEVEL=INFO`，你在命令行又传了 `--log-level DEBUG`，最终生效的是哪个级别？为什么？</summary>

**答案与解析**：  
最终生效的是 `DEBUG`。按照 `load_config()` 的优先级规则：**CLI 参数 > 系统环境变量 > `.env` 文件 > 默认值**，命令行临时参数拥有最高话语权。
</details>

<details>
<summary>自测题 3：在自动化脚本中，`--dry-run` 模式和 `--force` 参数分别用来防范什么风险？</summary>

**答案与解析**：  
`--dry-run`（试运行）让你在实际修改文件前预览将要发生的操作，防范“路径写错或逻辑有 Bug 导致批量改坏文件”；`--force` 防范脚本在不知情的情况下静默覆盖掉你已经写好的重要文件。
</details>
