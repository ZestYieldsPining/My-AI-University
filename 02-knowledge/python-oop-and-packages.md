# Python 面向对象、包组织与自定义异常（Week 2 知识卡片）

> 对应实战代码：[week02/task_tracker/](../01-learning/python-engineering/week02/task_tracker/) ｜ 单元测试：[test_task_tracker.py](../01-learning/python-engineering/week02/tests/test_task_tracker.py)

## 1. 标准包组织与 `__all__`
- **为什么拆包**：随着逻辑变大（模型、异常、解析、扫描），单文件会迅速失控；按**单一职责**拆成 `models.py`、`exceptions.py`、`parser.py`、`scanner.py`。
- **`__init__.py` 的作用**：作为包的“对外门面”，显式定义 `__all__` 导出公共 API，调用方只需 `from task_tracker import WorkspaceScanner`，内部重构不会破坏外部调用。

## 2. 自定义异常体系与异常链（`raise ... from exc`）
- **为什么需要领域基类**：定义 `class TaskTrackerError(Exception): ...`，再派生 `InvalidDirectoryError`、`InvalidTaskFileError`。上层 CLI 可用 `except TaskTrackerError` 统一兜底，测试与调用方又能按需精确捕获子类。
- **保留原始根因**：捕获底层 `UnicodeDecodeError` 后，用 `raise InvalidTaskFileError(...) from exc` 抛出业务异常，既提供清晰业务提示，又保留 `__cause__` 方便排错。

## 3. 面向对象：组合优于继承（依赖注入）
- `WorkspaceScanner` 不继承 `MarkdownTaskParser`，而是通过 `__init__(self, parser: MarkdownTaskParser | None = None)` 组合持有它。
- **好处**：未来需要换成自定义前缀或模拟解析器（Mock）做测试时，直接传入不同 `parser` 即可，零侵入。

## 4. `dataclass` 进阶校验与运算符重载
- **`__post_init__`**：在不可变 `dataclass` 创建后立即校验业务不变量（如拒绝负数计数），把非法状态挡在构造阶段。
- **`__add__`**：为值对象（Value Object）实现 `+` 聚合，代码可读性大幅提升；遇到非同类对象应返回 `NotImplemented`（而不是直接抛错）。
