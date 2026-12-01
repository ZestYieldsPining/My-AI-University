# Python 工程化 Week 3 实战计划：JSON 报告、Logging 日志、`.env` 配置与 `argparse` CLI

- **演进目标**：将 Week 2 的内存任务看板升级为一个具备工业级外围设施的命令行工具 `task_cli`，直接预演 V3.0 自动化所需的 **JSON 输出、结构化日志、安全配置与防误覆盖机制**。

## 核心工程能力对照

| 工程能力 | 对应文件 | 解决的实际问题 |
| :--- | :--- | :--- |
| **12-Factor 配置管理** | `task_cli/config.py` + `.env.example` | 遵循 `CLI 参数 > 系统环境变量 > .env 文件 > 默认值` 优先级；真实 `.env` 被 `.gitignore` 严格隔离 |
| **标准日志系统（`logging`）** | `task_cli/logger.py` | 取代到处写 `print()` 调试；支持 `DEBUG`/`INFO`/`WARNING` 分级与可选本地 `.log` 审计日志 |
| **JSON 序列化与安全落盘** | `task_cli/reporter.py` | 导出机器可读 JSON 报告；内置 `--dry-run` 试运行预览与**已存在文件防静默覆盖**（需显式 `--force`） |
| **标准命令行（`argparse`）** | `task_cli/cli.py` | 自动生成 `--help` 文档、校验参数合法性并返回标准进程退出码（`0` 成功 / 非 `0` 失败） |

## 常用运行命令（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 1. 查看完整命令行帮助
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --help

# 2. 在终端直接输出 JSON 格式任务报告（开启 INFO 日志）
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --log-level INFO

# 3. 安全试运行预览写入文件（--dry-run 不会真正修改磁盘）
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json --dry-run

# 4. 真正导出 JSON 报告并写入本地运行日志（logs/ 已被 .gitignore 忽略）
.\.venv\Scripts\python.exe 01-learning/python-engineering/week03/main.py --format json --output logs/report.json --log-file logs/run.log --force

# 5. 运行 Week 3 全部单元测试
.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week03/tests
```
