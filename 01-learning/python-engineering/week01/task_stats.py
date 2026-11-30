"""Week 1 工程实战：解析 Markdown 任务清单并统计完成情况。

工程要点：
1. 使用 @dataclass(frozen=True) 定义不可变结构化返回值，替代裸 tuple/dict。
2. 将“纯文本解析逻辑”与“文件 I/O”分离，便于后续编写 pytest 单元测试。
3. 使用 pathlib.Path 处理跨平台路径，避免硬编码反斜杠字符串拼接。
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TaskSummary:
    """Markdown 任务统计结果。"""

    done: int
    todo: int

    @property
    def total(self) -> int:
        return self.done + self.todo

    @property
    def completion_rate(self) -> float:
        """返回完成率（0.0 ~ 100.0，保留 1 位小数）；总任务为 0 时返回 0.0。"""
        if self.total == 0:
            return 0.0
        return round((self.done / self.total) * 100, 1)


def parse_markdown_tasks(content: str) -> TaskSummary:
    """统计 Markdown 文本中的已完成任务与未完成任务数量。

    规则：
    - 忽略每行首尾空白后：
      - 以 '- [x]' 或 '- [X]' 开头计为已完成（done）
      - 以 '- [ ]' 开头计为未完成（todo）
      - 其他行忽略
    """
    done = 0
    todo = 0
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith(("- [x]", "- [X]")):
            done += 1
        elif line.startswith("- [ ]"):
            todo += 1
    return TaskSummary(done=done, todo=todo)


def analyze_task_file(file_path: Path) -> TaskSummary:
    """读取指定 Markdown 文件并统计任务情况。

    要求：
    - 如果 file_path 不存在或不是文件，主动抛出 FileNotFoundError(f"任务文件不存在: {file_path}")
    - 使用 UTF-8 编码读取文本并调用 parse_markdown_tasks
    """
    if not file_path.is_file():
        raise FileNotFoundError(f"任务文件不存在: {file_path}")
    content = file_path.read_text(encoding="utf-8")
    return parse_markdown_tasks(content)


if __name__ == "__main__":
    # 通过相对当前脚本的位置定位仓库根目录，避免依赖终端当前工作目录
    repo_root = Path(__file__).resolve().parents[3]
    target_file = repo_root / "00-console" / "daily-tasks.md"

    summary = analyze_task_file(target_file)
    print(f"目标文件: {target_file.name}")
    print(
        f"已完成: {summary.done} | 未完成: {summary.todo} | "
        f"总计: {summary.total} | 完成率: {summary.completion_rate}%"
    )
