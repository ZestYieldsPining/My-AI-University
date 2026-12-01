"""任务扫描、Text/JSON 报告格式化与安全写盘模块。"""

from dataclasses import dataclass
from datetime import UTC, datetime
import json
import logging
from pathlib import Path
from typing import Any

DEFAULT_IGNORED_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "logs"}
)


class ReportError(Exception):
    """报告生成或写入失败时的业务异常基类。"""


class UnsafeOverwriteError(ReportError):
    """目标文件已存在且未授权覆盖（缺少 --force）时抛出。"""


@dataclass(frozen=True)
class FileTaskRecord:
    """单文件任务统计记录。"""

    relative_path: str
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

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.relative_path,
            "done": self.done,
            "todo": self.todo,
            "total": self.total,
            "completion_rate": self.completion_rate,
        }


@dataclass(frozen=True)
class ScanReport:
    """全仓扫描结果与结构化序列化能力。"""

    root_name: str
    generated_at: str
    files: tuple[FileTaskRecord, ...]

    @property
    def total_done(self) -> int:
        return sum(f.done for f in self.files)

    @property
    def total_todo(self) -> int:
        return sum(f.todo for f in self.files)

    @property
    def total_tasks(self) -> int:
        return self.total_done + self.total_todo

    @property
    def completion_rate(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return round((self.total_done / self.total_tasks) * 100, 1)

    def to_dict(self) -> dict[str, Any]:
        return {
            "workspace": self.root_name,
            "generated_at": self.generated_at,
            "summary": {
                "file_count": len(self.files),
                "done": self.total_done,
                "todo": self.total_todo,
                "total": self.total_tasks,
                "completion_rate": self.completion_rate,
            },
            "files": [item.to_dict() for item in self.files],
        }

    def render_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)

    def render_text(self) -> str:
        lines = [f"=== My-AI-University 任务报告（{self.root_name}）==="]
        for item in self.files:
            lines.append(
                f"- {item.relative_path:<40} "
                f"已完成: {item.done:>2} | 未完成: {item.todo:>2} | "
                f"完成率: {item.completion_rate:>5.1f}%"
            )
        lines.append("-" * 78)
        lines.append(
            f"总计 ({len(self.files)} 个文档) | "
            f"已完成: {self.total_done} | 未完成: {self.total_todo} | "
            f"总任务: {self.total_tasks} | 总完成率: {self.completion_rate}%"
        )
        return "\n".join(lines)


def _count_tasks(content: str) -> tuple[int, int]:
    done = 0
    todo = 0
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith(("- [x]", "- [X]")):
            done += 1
        elif line.startswith("- [ ]"):
            todo += 1
    return done, todo


def scan_workspace(
    root_dir: Path,
    *,
    include_empty: bool = False,
    ignored_dirs: frozenset[str] = DEFAULT_IGNORED_DIRS,
    logger: logging.Logger | None = None,
) -> ScanReport:
    """递归扫描指定目录下的 Markdown 任务文件。"""
    if not root_dir.is_dir():
        raise ReportError(f"扫描目录不存在或不是目录: {root_dir}")

    resolved_root = root_dir.resolve()
    if logger:
        logger.info("开始扫描目录: %s", resolved_root)

    records: list[FileTaskRecord] = []
    for md_file in sorted(resolved_root.rglob("*.md")):
        rel_parts = md_file.relative_to(resolved_root).parts[:-1]
        if any(part in ignored_dirs for part in rel_parts):
            if logger:
                logger.debug("跳过忽略目录文件: %s", md_file)
            continue

        content = md_file.read_text(encoding="utf-8")
        done, todo = _count_tasks(content)
        if include_empty or (done + todo) > 0:
            rel_str = md_file.relative_to(resolved_root).as_posix()
            records.append(FileTaskRecord(relative_path=rel_str, done=done, todo=todo))
            if logger:
                logger.debug("已统计 %s (done=%d, todo=%d)", rel_str, done, todo)

    generated_at = datetime.now(UTC).astimezone().isoformat(timespec="seconds")
    report = ScanReport(
        root_name=resolved_root.name,
        generated_at=generated_at,
        files=tuple(records),
    )
    if logger:
        logger.info(
            "扫描完成: 共 %d 个含任务文档，总任务 %d，完成率 %.1f%%",
            len(report.files),
            report.total_tasks,
            report.completion_rate,
        )
    return report


def safe_write_report(
    output_path: Path,
    content: str,
    *,
    dry_run: bool = False,
    force: bool = False,
    logger: logging.Logger | None = None,
) -> bool:
    """安全落盘：支持 dry-run 试运行，默认禁止静默覆盖已存在文件。

    返回值：True 表示已实际写入文件；False 表示仅 dry-run 预览未写盘。
    """
    if dry_run:
        if logger:
            logger.info(
                "[DRY-RUN] 预览写入 %s（共 %d 字符），未修改磁盘", output_path, len(content)
            )
        return False

    if output_path.exists() and not force:
        raise UnsafeOverwriteError(
            f"目标文件已存在，已阻止静默覆盖: {output_path}（如确认覆盖请添加 --force 参数）"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content + "\n", encoding="utf-8")
    if logger:
        logger.info("报告已安全写入: %s", output_path)
    return True
