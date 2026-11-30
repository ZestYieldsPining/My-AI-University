"""task_tracker 包的单元测试套件。"""

from pathlib import Path

import pytest

from task_tracker import (
    InvalidDirectoryError,
    InvalidTaskFileError,
    MarkdownTaskParser,
    TaskSummary,
    TaskTrackerError,
    WorkspaceScanner,
)


def test_task_summary_add_and_validation() -> None:
    a = TaskSummary(done=2, todo=1)
    b = TaskSummary(done=3, todo=4)
    merged = a + b
    assert merged == TaskSummary(done=5, todo=5)
    assert merged.total == 10
    assert merged.completion_rate == 50.0

    with pytest.raises(ValueError, match="不能为负数"):
        TaskSummary(done=-1, todo=0)


def test_parser_custom_prefixes_and_text() -> None:
    parser = MarkdownTaskParser(done_prefixes=("* [x]",), todo_prefixes=("* [ ]",))
    summary = parser.parse_text("* [x] 项 1\n* [ ] 项 2\n- [x] 非匹配前缀\n")
    assert summary == TaskSummary(done=1, todo=1)


def test_parser_rejects_non_markdown_and_missing_file(tmp_path: Path) -> None:
    parser = MarkdownTaskParser()
    txt_file = tmp_path / "notes.txt"
    txt_file.write_text("- [x] 文本文件", encoding="utf-8")

    with pytest.raises(InvalidTaskFileError, match="仅支持 .md 文件"):
        parser.parse_file(txt_file)

    with pytest.raises(InvalidTaskFileError, match="不存在"):
        parser.parse_file(tmp_path / "missing.md")


def test_parser_wraps_unicode_decode_error(tmp_path: Path) -> None:
    parser = MarkdownTaskParser()
    bad_file = tmp_path / "broken.md"
    bad_file.write_bytes(b"\xff\xfe\x00\x00")

    with pytest.raises(InvalidTaskFileError, match="无法使用 utf-8 解码") as exc_info:
        parser.parse_file(bad_file)
    assert isinstance(exc_info.value, TaskTrackerError)
    assert isinstance(exc_info.value.__cause__, UnicodeDecodeError)


def test_scanner_recursively_scans_and_skips_ignored_dirs(tmp_path: Path) -> None:
    (tmp_path / "00-console").mkdir()
    (tmp_path / "00-console" / "daily.md").write_text(
        "- [x] 完成 A\n- [ ] 待办 B\n", encoding="utf-8"
    )
    (tmp_path / "00-console" / "empty.md").write_text("# 无任务\n", encoding="utf-8")

    # .venv 中的 Markdown 应被忽略
    (tmp_path / ".venv" / "pkg").mkdir(parents=True)
    (tmp_path / ".venv" / "pkg" / "README.md").write_text(
        "- [ ] 不应被统计\n", encoding="utf-8"
    )

    scanner = WorkspaceScanner()
    report = scanner.scan(tmp_path)

    assert len(report.files) == 1
    assert report.files[0].relative_path.as_posix() == "00-console/daily.md"
    assert report.total_summary == TaskSummary(done=1, todo=1)

    report_with_empty = scanner.scan(tmp_path, include_empty=True)
    assert len(report_with_empty.files) == 2


def test_scanner_raises_on_invalid_directory(tmp_path: Path) -> None:
    scanner = WorkspaceScanner()
    with pytest.raises(InvalidDirectoryError, match="不存在或不是有效目录"):
        scanner.scan(tmp_path / "no-such-dir")
