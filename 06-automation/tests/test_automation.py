"""06-automation 自动化模块单元测试。"""

from pathlib import Path

from myaiu_auto import (
    OverwriteBlockedError,
    generate_weekly_draft,
    init_daily_section,
    search_markdown,
    write_weekly_draft,
)
import pytest


def test_init_daily_section_is_idempotent_and_supports_dry_run(tmp_path: Path) -> None:
    daily_file = tmp_path / "daily-tasks.md"
    daily_file.write_text("# 每日任务\n\n## 2026-11-30\n- [x] 旧任务\n", encoding="utf-8")

    # dry-run 不写入磁盘
    assert init_daily_section(daily_file, "2026-12-01", dry_run=True) is False
    assert "2026-12-01" not in daily_file.read_text(encoding="utf-8")

    # 首次执行插入在顶部日期之前
    assert init_daily_section(daily_file, "2026-12-01") is True
    content = daily_file.read_text(encoding="utf-8")
    assert content.index("## 2026-12-01") < content.index("## 2026-11-30")

    # 重复执行幂等跳过
    assert init_daily_section(daily_file, "2026-12-01") is False


def test_search_markdown_skips_ignored_dirs(tmp_path: Path) -> None:
    (tmp_path / "02-knowledge").mkdir()
    (tmp_path / "02-knowledge" / "retry.md").write_text(
        "# 重试策略\n使用指数退避处理 429。\n", encoding="utf-8"
    )
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "noise.md").write_text("指数退避 不应命中\n", encoding="utf-8")

    hits = search_markdown(tmp_path, "指数退避")
    assert len(hits) == 1
    assert hits[0].path == "02-knowledge/retry.md"
    assert hits[0].line_number == 2


def test_weekly_report_generation_and_overwrite_guard(tmp_path: Path) -> None:
    (tmp_path / "00-console").mkdir()
    (tmp_path / "00-console" / "daily-tasks.md").write_text(
        "- [x] 完成\n- [ ] 待办\n", encoding="utf-8"
    )
    (tmp_path / "02-knowledge").mkdir()
    (tmp_path / "02-knowledge" / "card1.md").write_text("# Card 1", encoding="utf-8")
    (tmp_path / "03-assistants").mkdir()
    (tmp_path / "03-assistants" / "01-mentor.md").write_text("# Mentor", encoding="utf-8")

    draft = generate_weekly_draft(tmp_path, "2026-W49")
    assert "1 / 2（总完成率 50.0%）" in draft
    assert "知识库沉淀卡片：1 篇" in draft
    assert "已就绪 AI 助手：1 / 6 个" in draft

    out = tmp_path / "logs" / "weekly.md"
    assert write_weekly_draft(out, draft, dry_run=True) is False
    assert not out.exists()

    assert write_weekly_draft(out, draft) is True
    with pytest.raises(OverwriteBlockedError, match="已阻止覆盖"):
        write_weekly_draft(out, draft)

    assert write_weekly_draft(out, draft, force=True) is True
