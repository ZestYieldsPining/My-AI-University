"""task_tracker 核心不可变数据模型。"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class TaskSummary:
    """单个文件或全局汇总的任务统计结果。"""

    done: int
    todo: int

    def __post_init__(self) -> None:
        if self.done < 0 or self.todo < 0:
            raise ValueError("done 和 todo 计数不能为负数")

    @property
    def total(self) -> int:
        return self.done + self.todo

    @property
    def completion_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return round((self.done / self.total) * 100, 1)

    def __add__(self, other: "TaskSummary") -> "TaskSummary":
        """支持使用 + 运算符聚合两个 TaskSummary（Python 魔术方法实践）。"""
        if not isinstance(other, TaskSummary):
            return NotImplemented
        return TaskSummary(done=self.done + other.done, todo=self.todo + other.todo)


@dataclass(frozen=True)
class FileReport:
    """单个 Markdown 文件的扫描报告。"""

    relative_path: Path
    summary: TaskSummary


@dataclass(frozen=True)
class WorkspaceReport:
    """整个工作区的多文件任务汇总报告。"""

    root: Path
    files: tuple[FileReport, ...]

    @property
    def total_summary(self) -> TaskSummary:
        acc = TaskSummary(done=0, todo=0)
        for report in self.files:
            acc = acc + report.summary
        return acc
