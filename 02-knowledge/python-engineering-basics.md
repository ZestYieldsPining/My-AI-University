# Python 工程化核心地基（Week 1 知识卡片）

> 对应实战代码：[task_stats.py](../01-learning/python-engineering/week01/task_stats.py) ｜ 单元测试：[test_task_stats.py](../01-learning/python-engineering/week01/test_task_stats.py)

## 1. 虚拟环境隔离（`venv`）
- **为什么需要**：不同项目依赖不同版本的库，绝不在系统全局 Python 中直接 `pip install`。
- **关键规范**：项目根目录运行 `python -m venv .venv`，并将 `.venv/` 写入 `.gitignore`，只共享代码和依赖清单，不上传虚拟环境本体。

## 2. 不可变数据结构（`@dataclass(frozen=True)`）
- **为什么需要**：相比裸 `tuple`（靠下标取值，极易出错）和裸 `dict`（拼错键名运行时才炸），`dataclass` 自带字段类型声明、自动 `__init__`/`__repr__`/`__eq__`。
- **`frozen=True` 的价值**：禁止实例创建后被意外篡改属性，减少隐蔽状态 Bug。

## 3. 跨平台路径处理（`pathlib.Path`）
- **为什么需要**：Windows 用 `\`、Linux/Docker 用 `/`，手写字符串拼接极易跨平台报错。
- **核心用法**：
  - `Path(__file__).resolve().parents[N]`：相对当前脚本位置找根目录，不依赖终端所在路径。
  - `file_path.is_file()` 与 `file_path.read_text(encoding="utf-8")`：简洁、显式指定编码。

## 4. 可测试设计与 `pytest`
- **架构原则**：把**纯逻辑函数**（`parse_markdown_tasks(content: str)`）与**文件 I/O 函数**（`analyze_task_file(file_path: Path)`）拆开。
- **测试隔离**：使用 `pytest` 内置的 `tmp_path` fixture 在临时目录生成测试文件，绝不污染真实的生产数据或笔记。
- **边界必测**：空输入（防除零 `ZeroDivisionError`）、大小写兼容、文件不存在抛 `FileNotFoundError`。
