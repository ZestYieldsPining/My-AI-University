# 第 2 课：Python 工程化地基（虚拟环境、类型注解、`dataclass`、`pathlib` 与 `pytest`）

> **本课对应源码**：[week01/task_stats.py](../01-learning/python-engineering/week01/task_stats.py) ｜ [test_task_stats.py](../01-learning/python-engineering/week01/test_task_stats.py)  
> **阅读前提**：你已经会写 Python 函数、循环、字典、生成器、装饰器。本课解决的是：**如何把“能交作业的脚本”升级为“团队敢用、不会莫名其妙崩掉的工程代码”。**

---

## 1. 为什么大一写脚本必须用虚拟环境（`.venv`）？

### 痛点场景
假设你大一上写了一个爬虫作业，用 `pip install httpx==0.24` 装到了电脑的全局 Python 里；大一下做另一个 AI 项目需要 `httpx==0.29`，新版改了接口。你一升级全局包，上学期能跑的程序直接报错挂掉！

### 底层原理（一点都不神秘）
运行 `python -m venv .venv` 做的事情非常简单：它在你项目里新建了一个叫 `.venv` 的独立小隔间，里面复制了一份干净的 `python.exe`（位于 `.venv\Scripts\python.exe`）和一个空空的包仓库 `site-packages/`。
- 当你用 **`.\.venv\Scripts\python.exe`** 运行或安装包时，所有第三方库只装在这个小隔间里，**彻底与系统全局 Python 隔离**。
- `.venv` 体积通常几十到几百 MB，所以必须写进 `.gitignore` 不传 GitHub；取而代之的是传一个几行字的清单文件 [requirements-dev.txt](../requirements-dev.txt)，换电脑时一行 `pip install -r requirements-dev.txt` 就能复现一模一样的环境。

---

## 2. 课堂写法 vs 工程写法（一眼看出差距）

假设我们要实现“统计 Markdown 文件里已完成和未完成任务数”。

### ❌ 大一课堂常见写法（能跑，但埋了 5 个雷）
```python
def count(p):
    f = open("00-console\\daily-tasks.md", "r")  # 雷1：反斜杠只支持Windows；雷2：没写utf-8；雷3：没用with关文件
    d = 0
    t = 0
    for line in f:
        if line.strip().startswith("- [x]"):
            d += 1
        elif line.strip().startswith("- [ ]"):
            t += 1
    return (d, t, d / (d + t))  # 雷4：如果文件空着，d+t==0 直接 ZeroDivisionError 崩溃！雷5：返回裸tuple，调用方全靠猜下标
```

### ✅ 大厂工程写法（Week 1 真实代码思路）
```python
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class TaskSummary:
    done: int
    todo: int

    @property
    def total(self) -> int:
        return self.done + self.todo

    @property
    def completion_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return round((self.done / self.total) * 100, 1)
```

---

## 3. 四大核心武器逐条拆解

### 武器 A：现代类型注解（Type Hints）
大一同学常问：“Python 不是动态类型吗？为什么还要写 `def parse(content: str) -> TaskSummary:`？”
1. **给未来自己和 IDE 看的说明书**：3 个月后你看到 `def calc(x, y):` 根本不知道 `x` 是字符串还是路径对象；写了类型注解，VS Code 会自动帮你代码补全，还能在运行前就用红线标出传错类型的低级 Bug。
2. **Python 3.10+ 现代写法**：直接用内置小写泛型 `list[str]`、`dict[str, int]`、联合类型 `Path | None`（不必再写旧式的 `Optional[Path]` 或 `List[str]`）。

### 武器 B：不可变数据结构 `@dataclass(frozen=True)`
- **为什么不用 `tuple`？** `res[0]`、`res[2]` 极易看错下标。
- **为什么不用普通 `dict`？** `res["compeltion_rate"]` 拼错字母要等代码跑到那一行才炸 `KeyError`。
- **为什么加 `frozen=True`？** 冻结对象，创建后禁止任何人写 `summary.done = 99` 去篡改它。工程中“只读结果对象”越不可变，越不容易出现莫名其妙的数据被改乱的 Bug。

### 武器 C：跨平台路径对象 `pathlib.Path`
| 你以前的字符串做法 | 工程 `pathlib` 写法 | 好处 |
| :--- | :--- | :--- |
| `root + "\\00-console\\a.md"` | `root / "00-console" / "a.md"` | 用 `/` 运算符拼路径，Windows/Linux/Mac 全自动兼容 |
| `os.path.exists(p) and os.path.isfile(p)` | `p.is_file()` | 语义直观，一行搞定 |
| `with open(p, encoding="utf-8") as f: f.read()` | `p.read_text(encoding="utf-8")` | 自动打开并关闭文件，绝不漏写 `encoding` |
| 写死 `"d:\\My-aiiuniversity"` | `Path(__file__).resolve().parents[3]` | 相对当前 `.py` 文件找根目录，不管终端 `cd` 在哪都能跑 |

*(注：`Path(__file__).resolve()` 是当前脚本的完整绝对路径；`.parent` 是上一层目录，`.parents[3]` 就是往上跳 4 级找到仓库根目录。)*

### 武器 D：可测试架构 + `pytest` 单元测试
为什么 Week 1 要刻意把代码拆成 `parse_markdown_tasks(content: str)` 和 `analyze_task_file(file_path: Path)` 两个函数？
- **纯逻辑函数**只收字符串、吐数据，完全不碰硬盘！测试它连文件都不用建。
- **I/O 函数**专门负责检查文件存在、读文件，然后转交给纯逻辑函数。

`pytest` 的两个核心魔法：
1. **自动发现**：只要文件名叫 `test_*.py`、函数名叫 `test_*`，`pytest` 就会自动跑它；用原生 `assert` 断言失败时会自动打印左右两边的真实值。
2. **临时文件夹 `tmp_path`**：你只需要在测试函数参数里写 `def test_xxx(tmp_path: Path):`，`pytest` 会自动在系统临时区为你造一个一次性的空文件夹，测完自动清理，**永远不会弄脏你真实的 `00-console/daily-tasks.md`**！

---

## 4. 源码导读指引

现在打开 [week01/task_stats.py](../01-learning/python-engineering/week01/task_stats.py) 和 [test_task_stats.py](../01-learning/python-engineering/week01/test_task_stats.py)，重点看：
1. `TaskSummary.completion_rate` 里第 1 行的 `if self.total == 0: return 0.0`（防御式编程：先把最坏的边界条件拦住并提前 `return`）。
2. `test_task_summary_is_immutable` 里怎么用 `with pytest.raises(AttributeError):` 验证“它确实禁止被修改”。

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么在 `TaskSummary` 中写了 `@property def total(self)`，而不把它直接当成字段存进 `__init__` 里？</summary>

**答案与解析**：  
`total` 完全由 `done + todo` 计算决定（衍生状态）。如果把它做成普通字段让人传入 `TaskSummary(done=3, todo=2, total=10)`，就会出现自相矛盾的脏数据！用 `@property` 动态计算，保证了数据永远一致。
</details>

<details>
<summary>自测题 2：在测试 `analyze_task_file` 时，为什么不直接测试仓库里真实的 `00-console/daily-tasks.md`，而要费劲用 `tmp_path` 现写一个假文件？</summary>

**答案与解析**：  
因为真实的 `daily-tasks.md` 每天都在变化！如果测试写死 `assert result.done == 10`，明天你新完成一个任务，单元测试就莫名其妙全红了。好测试必须**确定、可重复、与外部真实状态完全隔离**。
</details>

<details>
<summary>自测题 3：`Path(__file__).resolve().parents[3]` 里的 `[3]` 是怎么数出来的？</summary>

**答案与解析**：  
`task_stats.py` 位于 `d:\My-aiiuniversity\01-learning\python-engineering\week01\task_stats.py`：  
- `parents[0]` = `week01`  
- `parents[1]` = `python-engineering`  
- `parents[2]` = `01-learning`  
- `parents[3]` = `My-aiiuniversity`（仓库根目录）
</details>
