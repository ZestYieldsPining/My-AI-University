"""递归扫描工作区 Markdown 任务的扫描器。"""

from pathlib import Path

from .exceptions import InvalidDirectoryError
from .models import FileReport, WorkspaceReport
from .parser import MarkdownTaskParser

DEFAULT_IGNORED_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules"}
)


class WorkspaceScanner:
    """递归扫描指定目录中的所有 Markdown 任务并汇总。

    采用依赖注入（组合优于继承）：允许外部传入自定义 MarkdownTaskParser。
    """

    def __init__(
        self,
        parser: MarkdownTaskParser | None = None,
        ignored_dirs: frozenset[str] = DEFAULT_IGNORED_DIRS,
    ) -> None:
        self.parser = parser or MarkdownTaskParser()
        self.ignored_dirs = ignored_dirs

    def _should_skip(self, path: Path, root: Path) -> bool:
        """检查文件相对路径的任意父目录是否命中忽略名单。"""
        relative_parts = path.relative_to(root).parts[:-1]
        return any(part in self.ignored_dirs for part in relative_parts)

    def scan(self, root_dir: Path, *, include_empty: bool = False) -> WorkspaceReport:
        """扫描目录并返回按相对路径排序的汇总报告。"""
        if not root_dir.is_dir():
            raise InvalidDirectoryError(f"扫描目录不存在或不是有效目录: {root_dir}")

        resolved_root = root_dir.resolve()
        reports: list[FileReport] = []

        for md_file in sorted(resolved_root.rglob("*.md")):
            if self._should_skip(md_file, resolved_root):
                continue
            summary = self.parser.parse_file(md_file)
            if include_empty or summary.total > 0:
                reports.append(
                    FileReport(
                        relative_path=md_file.relative_to(resolved_root),
                        summary=summary,
                    )
                )

        return WorkspaceReport(root=resolved_root, files=tuple(reports))
