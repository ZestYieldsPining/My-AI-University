# Python 工程化 Week 3 实验手册：JSON、Logging、`.env` 配置与 `argparse`

> **前置必读**：先精读 [第 4 课：JSON 数据交换、标准日志、`.env` 配置与命令行开发](../../../02-knowledge/python-json-logging-cli-config.md)。

---

## 一、源码逐文件导读

按数据流从“配置加载 → 日志准备 → 扫描落盘 → 命令行解析”阅读 `week03/task_cli/`：

1. **[config.py](./task_cli/config.py)**
   - 重点读 `load_config()` 里的内部辅助函数 `get_setting()`：先查 `sys_env`（系统环境变量），再查 `file_env`（`.env` 文件），最后回退 `default`，再加上外层的 `cli_format or ...`，完美实现 4 层优先级！
2. **[logger.py](./task_cli/logger.py)**
   - 重点看第 17 行：为什么每次都先 `for handler in list(logger.handlers): handler.close(); logger.removeHandler(handler)`？（如果没有这 3 行，单元测试连续调两次 `run_cli`，屏幕就会把每条日志打两遍、三遍！）。
3. **[reporter.py](./task_cli/reporter.py)**
   - 看 `ScanReport.to_dict()` 和 `render_json()`（注意 `ensure_ascii=False, indent=2`）。
   - 看 `safe_write_report()` 的两道安全门：`if dry_run:` 和 `if output_path.exists() and not force:`。
4. **[cli.py](./task_cli/cli.py)**
   - 看 `build_parser()` 如何把命令行参数变成强类型对象，看 `run_cli()` 如何返回进程退出码 `0 / 1 / 2`。

---

## 二、终端动手实验清单（Windows PowerShell，位于 `d:\My-aiiuniversity`）

建议亲手把这 4 个实验全部跑一遍，感受什么是专业 CLI 工具：

```powershell
# 实验 1：查看自动生成的 --help 帮助文档
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --help

# 实验 2：试运行预览写入文件（观察日志打在 stderr，且 logs/ 下不会真的生成 report.json）
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json --dry-run --log-level INFO

# 实验 3：真正写入 report.json，然后故意不加 --force 再跑一次，观察“防静默覆盖拦截”！
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json

# 实验 4：加上 --force 允许覆盖，并查看 logs/run.log 里记录的审计日志
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json --log-file logs/run.log --log-level INFO --force
```
- **预期现象**：实验 3 第二次执行会被拦截报错（退出码非 0），实验 4 才会成功覆盖并生成审计日志。

---

## 三、小步微改练手题

**任务目标**：给 `task_cli` 增加一个 `--only-pending` 开关参数，只输出还存在未完成任务（`todo > 0`）的文档！
1. **改动位置 1**（[cli.py](./task_cli/cli.py)）：在 `build_parser()` 新增 `parser.add_argument("--only-pending", action="store_true", help="...")`。
2. **改动位置 2**（[reporter.py](./task_cli/reporter.py)）：在 `scan_workspace()` 增加 `only_pending: bool = False` 参数，过滤掉 `todo == 0` 的文件。
3. **验证**：在 [test_task_cli.py](./tests/test_task_cli.py) 新增一条测试并用 `pytest` 跑通，最后用 `ruff check .` 确认格式零警告。
