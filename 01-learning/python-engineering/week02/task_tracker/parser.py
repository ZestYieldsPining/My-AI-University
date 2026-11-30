"""面向对象的 Markdown 任务解析器。"""

from pathlib import Path

from .exceptions import InvalidTaskFileError
from .models import TaskSummary


class MarkdownTaskParser:
    """解析 Markdown 文本或文件中的复选框任务。

    相比纯函数，封装成类后可以统一管理前缀规则、文件后缀校验与编码配置。
    """

    def __init__(
        self,
        *,
        done_prefixes: tuple[str, ...] = ("- [x]", "- [X]"),
        todo_prefixes: tuple[str, ...] = ("- [ ]",),
        encoding: str = "utf-8",
    ) -> None:
        self.done_prefixes = done_prefixes
        self.todo_prefixes = todo_prefixes
        self.encoding = encoding

    def parse_text(self, content: str) -> TaskSummary:
        """从纯文本解析任务统计（纯逻辑，无 I/O）。"""
        done = 0
        todo = 0
        for raw_line in content.splitlines():
            line = raw_line.strip()
            if line.startswith(self.done_prefixes):
                done += 1
            elif line.startswith(self.todo_prefixes):
                todo += 1
        return TaskSummary(done=done, todo=todo)

    def parse_file(self, file_path: Path) -> TaskSummary:
        """校验并读取单个 Markdown 文件。"""
        if not file_path.is_file():
            raise InvalidTaskFileError(f"任务文件不存在或不是文件: {file_path}")
        if file_path.suffix.lower() != ".md":
            raise InvalidTaskFileError(f"仅支持 .md 文件，当前文件: {file_path.name}")

        try:
            content = file_path.read_text(encoding=self.encoding)
        except UnicodeDecodeError as exc:
            raise InvalidTaskFileError(
                f"文件无法使用 {self.encoding} 解码: {file_path}"
            ) from exc

        return self.parse_text(content)
