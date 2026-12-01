# 第 3 课：面向对象设计、Python 标准包与自定义异常（Week 2 深度讲义）

> **本课对应源码**：[week02/task_tracker/](../01-learning/python-engineering/week02/task_tracker/__init__.py) ｜ [test_task_tracker.py](../01-learning/python-engineering/week02/tests/test_task_tracker.py)  
> **解决的问题**：Week 1 只有一个 `.py` 文件、只统计 1 个文件。当需求变成“递归扫描整个仓库几十个文件夹、支持自定义配置、区分多种错误”时，怎么把代码拆得清清楚楚、不写成一锅粥？

---

## 1. 什么时候该写函数，什么时候该写类（Class）？

大一学面向对象（OOP）时最容易陷入两个极端：要么全部写 `def` 函数；要么为了用 `class` 把两个毫无关联的函数硬塞进一个类里。

**一句大白话判断标准**：
- 如果一件事**只需要输入 → 处理 → 输出，不需要记住任何配置或状态**，写普通函数就够了（比如 `two_sum`）。
- 如果你需要**记住一组配置或规则（状态），并且围绕这组配置提供多个配合动作**，就该用类了！
  - 比如 `MarkdownTaskParser` 要记住：`哪些前缀算已完成`、`哪些算未完成`、`文件用什么编码`。然后对外提供 `parse_text()` 和 `parse_file()`。

---

## 2. 课堂写法 vs 工程写法（怎么优雅地拆包）

### ❌ 大一常见写法（单文件 400 行大杂烩）
所有模型、解析逻辑、目录遍历、异常处理、打印输出全挤在一个 `main.py` 里，且出错一律 `print("出错了"); return None`。调用方拿到 `None` 根本不知道是“目录打不开”还是“文件编码坏了”。

### ✅ 大厂工程写法（按单一职责拆成标准包）
```text
week02/
├── main.py                    # 只管入口调度和把结果打印到屏幕
└── task_tracker/              # 标准 Python 包（因为有 __init__.py）
    ├── __init__.py            # 包的门面：只把外部需要用的名字通过 __all__ 暴露出去
    ├── exceptions.py          # 自定义业务异常：精确描述“哪里错了”
    ├── models.py              # 不可变数据模型：TaskSummary / FileReport / WorkspaceReport
    ├── parser.py              # 单文件解析器：MarkdownTaskParser
    └── scanner.py             # 仓库递归扫描器：WorkspaceScanner
```

### 包内部怎么互相导入？（相对导入 vs 绝对导入）
在 `task_tracker/scanner.py` 里你会看到：
```python
from .exceptions import InvalidDirectoryError
from .models import FileReport, WorkspaceReport
from .parser import MarkdownTaskParser
```
这里的 `.` 意思就是**“从我所在的同一个包目录下找”**。好处是：将来哪怕你把 `task_tracker` 这个文件夹改名叫 `my_tracker`，包里面这几行相对导入一行都不用改！

---

## 3. 三大核心工程技巧逐条拆解

### 技巧 A：组合优于继承（依赖注入）
新手学了继承总想写 `class WorkspaceScanner(MarkdownTaskParser):`（让扫描器继承解析器）。这是**反模式**——“扫描器是一种解析器”在逻辑上就不通（就像汽车不是一种发动机，而是**拥有**一台发动机）。

看看 Week 2 源码 [scanner.py](../01-learning/python-engineering/week02/task_tracker/scanner.py) 是怎么写的：
```python
class WorkspaceScanner:
    def __init__(
        self,
        parser: MarkdownTaskParser | None = None,
        ignored_dirs: frozenset[str] = DEFAULT_IGNORED_DIRS,
    ) -> None:
        self.parser = parser or MarkdownTaskParser()
        self.ignored_dirs = ignored_dirs
```
**妙处在哪？** 平时用默认解析器；如果明天你想统计 `* [x]` 星号格式的待办，只需传入自定义 `WorkspaceScanner(parser=MarkdownTaskParser(done_prefixes=("* [x]",)))`，**扫描器一行代码都不用改**！这就叫**组合 + 依赖注入**。

### 技巧 B：自定义异常体系与 `raise ... from exc`
```python
class TaskTrackerError(Exception):
    """所有业务异常的统一基类。"""

class InvalidDirectoryError(TaskTrackerError): ...
class InvalidTaskFileError(TaskTrackerError): ...
```
为什么要建一个空的基类 `TaskTrackerError`？
1. 在 `main.py` 最外层，你可以只写一句 `except TaskTrackerError as exc:` 就把包里所有业务错误兜住、优雅提示并退出。
2. 在单元测试里，你可以精确检查 `pytest.raises(InvalidTaskFileError)`，确保确实是预期的那种错误。
3. **保留案发现场（异常链）**：当底层读取文件抛出 `UnicodeDecodeError` 时，在 `parser.py` 里写：
   ```python
   raise InvalidTaskFileError(f"文件无法使用 {self.encoding} 解码: {file_path}") from exc
   ```
   `from exc` 的作用是把原始错误挂载到 `__cause__` 上——既给了用户看得懂的中文提示，又没丢掉底层报错线索！

### 技巧 C：`dataclass` 校验（`__post_init__`）与运算符重载（`__add__`）
- **`__post_init__`**：在 `@dataclass` 自动生成完 `__init__` 赋值后立刻执行。我们在 `TaskSummary` 里用它拦截 `done < 0`，**不让非法对象诞生在这个世界上**。
- **`__add__`**：实现了 `summary_a + summary_b`，让 `WorkspaceReport.total_summary` 可以用干净的 `acc = acc + report.summary` 累加所有文件任务数。如果对方不是 `TaskSummary`，按 Python 协议规范返回 `NotImplemented`（注意不是 `raise NotImplementedError`！）。

---

## 4. 源码导读指引

建议按以下顺序打开 `week02` 代码精读一遍：
1. [exceptions.py](../01-learning/python-engineering/week02/task_tracker/exceptions.py)（15 行，看异常继承关系）
2. [models.py](../01-learning/python-engineering/week02/task_tracker/models.py)（看 `__post_init__` 和 `__add__`）
3. [parser.py](../01-learning/python-engineering/week02/task_tracker/parser.py)（看 `raise ... from exc`）
4. [scanner.py](../01-learning/python-engineering/week02/task_tracker/scanner.py)（看 `rglob("*.md")` 递归查找和 `_should_skip` 跳过 `.venv`/`.git`）
5. [__init__.py](../01-learning/python-engineering/week02/task_tracker/__init__.py)（看对外暴露的 `__all__`）

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么 `WorkspaceScanner` 要把 `parser` 当作 `__init__` 参数传进来，而不是直接让它继承 `MarkdownTaskParser`？</summary>

**答案与解析**：  
扫描器和解析器是“has-a（拥有）”关系而不是“is-a（是一种）”关系。使用组合 + 依赖注入，可以让解析规则灵活替换（如传入不同前缀的 parser 或测试替身），同时避免把解析器的内部方法意外暴露成扫描器的接口。
</details>

<details>
<summary>自测题 2：在 `exceptions.py` 里，`InvalidTaskFileError` 直接继承 `Exception` 不行吗？为什么中间还要多写一个空类 `TaskTrackerError`？</summary>

**答案与解析**：  
多一个领域基类 `TaskTrackerError` 后，上层调用者（如 `main.py`）只需写一次 `except TaskTrackerError:` 就能统一捕获该包抛出的所有预期业务错误，而不必把十几个子类异常名全列一遍，同时也不会误捕获真正的系统级 Bug（如 `MemoryError` 或代码拼写错误 `NameError`）。
</details>

<details>
<summary>自测题 3：在 `__add__` 方法中发现 `other` 不是 `TaskSummary` 时，为什么要 `return NotImplemented` 而不是直接 `raise TypeError`？</summary>

**答案与解析**：  
`NotImplemented` 是 Python 运算符协议的特殊哨兵值。返回它之后，Python 解释器还有机会去尝试调用右操作数的反向方法 `other.__radd__(self)`；如果两边都返回 `NotImplemented`，Python 会自动抛出标准的 `TypeError`。
</details>
