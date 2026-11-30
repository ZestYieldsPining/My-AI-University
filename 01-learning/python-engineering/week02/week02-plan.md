# Python 工程化 Week 2 实战计划：OOP、标准包组织与自定义异常

- **演进目标**：将 Week 1 的单文件脚本 `task_stats.py` 重构为标准、可导入、可扩展的 Python 包 `task_tracker`，能够递归扫描整个 `My-AI-University` 仓库并汇总所有 Markdown 文件的任务进度。

## 核心工程能力对照

| 工程能力 | 对应文件 | 解决的实际问题 |
| :--- | :--- | :--- |
| **包与公共接口（`__all__`）** | `task_tracker/__init__.py` | 隐藏内部实现细节，调用方只需 `from task_tracker import WorkspaceScanner` |
| **自定义异常体系** | `task_tracker/exceptions.py` | 区分业务错误（目录非法、非 Markdown 文件、读取编码异常），便于上层统一捕获 `TaskTrackerError` |
| **分层数据模型** | `task_tracker/models.py` | `TaskSummary` → `FileReport` → `WorkspaceReport`，支持多文件不可变聚合 |
| **面向对象与组合** | `task_tracker/parser.py` & `scanner.py` | `WorkspaceScanner` 通过依赖注入持有 `MarkdownTaskParser`，职责清晰、易替换、易测试 |

## 运行与验证命令（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 运行仓库任务汇总看板
.\.venv\Scripts\python.exe 01-learning/python-engineering/week02/main.py

# 运行 Week 2 全部单元测试
.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week02/tests
```
