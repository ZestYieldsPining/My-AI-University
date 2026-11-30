"""task_stats 模块的单元测试。"""

from pathlib import Path

import pytest

from task_stats import TaskSummary, analyze_task_file, parse_markdown_tasks


def test_parse_markdown_tasks_normal() -> None:
    sample = """
    # 今日任务
    - [x] 完成仓库初始化
    - [X] 配置 GitHub Private 仓库
    - [ ] 完成每日英语
    普通说明行不应被统计
    """
    result = parse_markdown_tasks(sample)
    assert result == TaskSummary(done=2, todo=1)
    assert result.total == 3
    assert result.completion_rate == 66.7


def test_parse_markdown_tasks_empty_prevents_zero_division() -> None:
    result = parse_markdown_tasks("# 没有任何任务的行\n纯文本内容\n")
    assert result == TaskSummary(done=0, todo=0)
    assert result.total == 0
    assert result.completion_rate == 0.0


def test_task_summary_is_immutable() -> None:
    summary = TaskSummary(done=1, todo=1)
    with pytest.raises(AttributeError):
        summary.done = 5  # type: ignore[misc]


def test_analyze_task_file_with_tmp_path(tmp_path: Path) -> None:
    md_file = tmp_path / "sample-tasks.md"
    md_file.write_text("- [x] 任务 A\n- [ ] 任务 B\n", encoding="utf-8")

    result = analyze_task_file(md_file)
    assert result == TaskSummary(done=1, todo=1)
    assert result.completion_rate == 50.0


def test_analyze_task_file_missing_raises(tmp_path: Path) -> None:
    missing_file = tmp_path / "does-not-exist.md"
    with pytest.raises(FileNotFoundError, match="任务文件不存在"):
        analyze_task_file(missing_file)
