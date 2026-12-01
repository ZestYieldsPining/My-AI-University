# Python 工程化 Week 1 实验手册：环境隔离、`dataclass`、`pathlib` 与 `pytest`

> **代码现状**：样板代码已由系统生成并通过测试。现在请按这份实验手册**先读懂、再做实验、最后小步微改**。

---

## 一、本周前置必读讲义

1. 先读 [第 0 课：计算机工程常识](../../02-knowledge/00-freshman-cs-survival-guide.md)（重点看：CWD 工作目录、`PATH`、UTF-8）
2. 再读 [第 2 课：Python 工程化地基](../../02-knowledge/python-engineering-basics.md)（重点看：为什么不用裸 `tuple`/`dict`、为什么拆出纯逻辑函数）

---

## 二、源码逐行导读（跟着看 10 分钟就能全懂）

打开 [task_stats.py](./week01/task_stats.py)，按下面顺序阅读：
1. **第 13–29 行 `TaskSummary` 类**：
   - `@dataclass(frozen=True)` 让 `done` 和 `todo` 一旦创建就无法篡改。
   - 关注 `completion_rate` 的第 1 句 `if self.total == 0: return 0.0`：这就是工程里最常见的**防御式前置返回**（先挡住零除异常，再算主逻辑）。
2. **第 32–49 行 `parse_markdown_tasks(content: str)`**：
   - 它是纯字符串处理函数，**一行文件读写都没有**。思考：`line.startswith(("- [x]", "- [X]"))` 为什么传了一个元组？（Python 的 `startswith` 原生支持传元组，省去写 `or`）。
3. **第 52–62 行 `analyze_task_file(file_path: Path)`**：
   - 先用 `file_path.is_file()` 检查，再用 `read_text(encoding="utf-8")` 读取后转交给上面的纯逻辑函数。
4. **第 65–74 行 `if __name__ == "__main__":`**：
   - 用 `Path(__file__).resolve().parents[3]` 找仓库根目录，确保不管你在哪启动，目标文件永远指准 `00-console/daily-tasks.md`。

接着打开 [test_task_stats.py](./week01/test_task_stats.py)，看第 36 行 `tmp_path: Path` 是怎么临时造假文件、测完不污染真实仓库的。

---

## 三、终端动手实验清单（Windows PowerShell，位于 `d:\My-aiiuniversity`）

请亲手运行以下 3 条命令，并观察预期现象：

```powershell
# 实验 1：运行主脚本，查看 daily-tasks.md 当前统计结果
.\.venv\Scripts\python.exe 01-learning/python-engineering/week01/task_stats.py

# 实验 2：运行本周 5 个单元测试，看 -v 输出的每个用例名字
.\.venv\Scripts\python.exe -m pytest -v 01-learning/python-engineering/week01/test_task_stats.py

# 实验 3：验证虚拟环境确实和系统环境隔离（查看 .venv 里的 python 路径）
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable)"
```
- **预期现象**：实验 3 必须打印 `D:\My-aiiuniversity\.venv\Scripts\python.exe`，说明你用对了隔离环境。

---

## 四、小步微改练手题（建议本周动手做这一题！）

**任务目标**：目前的 `parse_markdown_tasks` 只识别 `- [x]` 短横线开头的任务。如果有人在 Markdown 里用星号 `* [x] 任务` 或缩进 `  - [ ] 子任务` 呢？
1. **现状检查**：缩进的 `  - [ ]` 因为调用了 `.strip()` 已经支持，但 `* [x]` 和 `* [ ]` 还不识别！
2. **你的改动（只改 3 行）**：
   - 修改 `task_stats.py` 里的 `startswith(...)`，同时兼容 `("- [x]", "- [X]", "* [x]", "* [X]")` 与 `("- [ ]", "* [ ]")`。
   - 在 `test_task_stats.py` 里新增一个测试函数 `test_parse_asterisk_tasks()`，断言 `* [x] A\n* [ ] B\n` 能统计出 `done=1, todo=1`。
3. **验收**：重新运行 `pytest -v 01-learning/python-engineering/week01/test_task_stats.py`，看到 **6 passed** 就成功了！
