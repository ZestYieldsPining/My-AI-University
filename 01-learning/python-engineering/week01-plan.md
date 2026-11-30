# Python 工程化 Week 1 实战计划

- **周期**：2026-11-30 ~ 2026-12-06
- **前置前提**：你已掌握 Python 基础与生成器/迭代器/装饰器，本周直接切入**写工程代码必会的 4 个习惯**。
- **本周实战题目（为 V3.0 自动化热身）**：写一个轻量、带类型注解和单元测试的脚本，读取 `00-console/daily-tasks.md`，准确统计已完成（`- [x]`）和未完成（`- [ ]`）的任务数量与完成率。

---

## 本周 4 个渐进步骤（每次只做一步）

### Step 1：搭建独立虚拟环境与测试依赖（当前第一步）
- **目标**：养成“绝不在系统全局 Python 里乱装包”的工程习惯。
- **知识点**：`python -m venv .venv`、激活环境、`pip install pytest`、理解为什么 `.venv/` 必须写进 `.gitignore`。
- **验收标准**：在虚拟环境中执行 `pytest --version` 正常输出版本号，且 `git status` 看不到 `.venv/`。

### Step 2：用 `pathlib` + `dataclass` + 类型注解实现任务统计模块
- **目标文件**：`01-learning/python-engineering/week01/task_stats.py`
- **要求**：
  - 禁止用字符串拼接路径，统一使用 `pathlib.Path`（跨 Windows/Linux 兼容）。
  - 定义 `@dataclass(frozen=True)` 的 `TaskSummary` 数据结构（含 `done: int`、`todo: int`、`total: int`、`completion_rate: float`）。
  - 所有函数必须有完整参数和返回值类型注解；处理文件不存在和任务总数为 0（防除零错误）的边界情况。

### Step 3：编写 `pytest` 单元测试覆盖正常与边界场景
- **目标文件**：`01-learning/python-engineering/week01/test_task_stats.py`
- **要求**：
  - 至少覆盖 4 个测试用例：正常 Markdown 文本、空文件（0 任务防除零）、大小写 `- [X]` 兼容、文件路径不存在抛出 `FileNotFoundError`。
  - 使用 `pytest` 的 `tmp_path` fixture 创建临时测试文件，不污染真实笔记。

### Step 4：Code Review + 沉淀知识卡片 + Git 推送
- 把你写好的 `task_stats.py` 和 `test_task_stats.py` 发给 **编程学习导师**（或直接发给我）做一次 4 段式 Code Review。
- 将本周学到的 `pathlib` / `dataclass` / `pytest` 要点浓缩成 1 篇卡片存入 `02-knowledge/`，提交并推送到 GitHub。
