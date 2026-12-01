# Python 工程化 Week 2 实验手册：OOP、标准包与自定义异常

> **前置必读**：先精读 [第 3 课：面向对象设计、Python 标准包与自定义异常](../../../02-knowledge/python-oop-and-packages.md)。

---

## 一、源码逐文件导读（建议按依赖从底向上读）

把 `week02/task_tracker/` 想象成搭积木，按被依赖顺序逐个打开精读：

1. **底层 1：[exceptions.py](./task_tracker/exceptions.py)**（15 行）
   - 先看懂 3 个异常类的继承树：`Exception` → `TaskTrackerError` → `InvalidDirectoryError` / `InvalidTaskFileError`。
2. **底层 2：[models.py](./task_tracker/models.py)**（55 行）
   - 重点看 `TaskSummary.__post_init__` 如何拦住负数；看 `__add__` 如何让两个 `TaskSummary` 直接用 `+` 号相加。
   - 看 `WorkspaceReport` 如何用 `files: tuple[FileReport, ...]`（用不可变 `tuple` 存列表，防止外部修改报告）。
3. **中层 3：[parser.py](./task_tracker/parser.py)**（48 行）
   - 看 `MarkdownTaskParser.__init__` 里的 `*` 星号参数（强制后面必须用关键字传参，如 `done_prefixes=...`，防止传错位置）。
   - 看 `parse_file()` 如何校验 `.md` 后缀，并用 `raise ... from exc` 包装编码错误。
4. **上层 4：[scanner.py](./task_tracker/scanner.py)**（45 行）
   - 看 `WorkspaceScanner` 如何组合持有 `self.parser`，以及 `_should_skip()` 如何利用 `Path.relative_to(root).parts[:-1]` 跳过 `.git` 和 `.venv`。
5. **门面与入口**：[__init__.py](./task_tracker/__init__.py)（看 `__all__`）→ [main.py](./main.py)（看最外层 `except TaskTrackerError` 兜底）。

---

## 二、终端动手实验清单（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
# 实验 1：运行全仓任务看板，观察所有含任务 Markdown 的汇总结果
.\.venv\Scripts\python.exe 01-learning/python-engineering/week02/main.py

# 实验 2：运行 Week 2 单元测试（重点看异常链和忽略 .venv 目录的测试）
.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week02/tests

# 实验 3：故意测试非法目录异常，观察自定义异常的报错效果
.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0, '01-learning/python-engineering/week02'); from pathlib import Path; from task_tracker import WorkspaceScanner; WorkspaceScanner().scan(Path('不存在的目录'))"
```
- **预期现象**：实验 3 会准确抛出 `task_tracker.exceptions.InvalidDirectoryError`，而不是让人看不懂的系统底层报错。

---

## 三、小步微改练手题（亲自改造 `task_tracker`）

**任务目标**：现在的 `main.py` 按文件名排序打印所有文件。如果我们希望**优先把“还有未完成任务（`todo > 0`）”的文档排在最前面，方便每天一眼盯住待办**，该怎么改？
1. **思路**：可以在 `WorkspaceReport`（[models.py](./task_tracker/models.py)）新增一个方法 `pending_files(self) -> tuple[FileReport, ...]`，只返回 `report.summary.todo > 0` 的文档（并用 `sorted(..., key=lambda r: r.summary.todo, reverse=True)` 按待办数量从高到低排）。
2. **验证**：在 [test_task_tracker.py](./tests/test_task_tracker.py) 里补充一个测试验证 `pending_files()` 的过滤与排序是否正确。
3. **验收**：运行 `.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week02/tests` 全部变绿！
