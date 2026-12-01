# Python JSON、Logging、配置与 CLI 工程实践（Week 3 知识卡片）

> 对应实战代码：[week03/task_cli/](../01-learning/python-engineering/week03/task_cli/) ｜ 单元测试：[test_task_cli.py](../01-learning/python-engineering/week03/tests/test_task_cli.py)

## 1. 12-Factor 配置优先级与 `.env` 安全隔离
- **标准优先级**：`CLI 参数 > 系统环境变量 > 本地 .env 文件 > 代码默认值`。
- **安全规范**：在 `.gitignore` 中写 `.env`、`.env.*`、再补一行 `!.env.example`。仓库只提交不含密钥的 `.env.example` 作为文档，真实 API Key 只存在本地 `.env` 或系统环境变量中。

## 2. `logging` 日志与 `stdout` / `stderr` 分离
- **为什么不用 `print()` 打日志**：`print()` 无法按级别开关，还会污染 `stdout`——当你用 `--format json` 配合管道重定向时，混入的调试文本会直接把 JSON 破坏掉。
- **最佳实践**：日志输出到 `sys.stderr`（及可选审计 `.log` 文件），`stdout` 只输出干净的业务结果；同时在 `setup_logger()` 中清理旧 Handler，防止多次调用重复打印或句柄泄漏。

## 3. JSON 序列化规范
- 数据模型提供 `to_dict()` 方法，再用 `json.dumps(..., ensure_ascii=False, indent=2)` 序列化（`ensure_ascii=False` 让中文可读，而不是 `\u4e2d\u6587`）。
- 报告中带标准 ISO-8601 时间戳（含时区），方便后续自动化归档与对比。

## 4. `argparse` CLI 与自动化安全红线
- **进程退出码约定**：`0` 表示成功，`1` 表示业务/运行失败，`2` 表示参数或配置错误，方便未来被脚本或 CI 编排。
- **写盘保护**：所有自动化写入/修改工具都应内置 `--dry-run`（仅预览不落盘）和防静默覆盖检查（目标文件已存在时拒绝覆盖，除非显式传 `--force`）。
