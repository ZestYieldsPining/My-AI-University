"""汇总全仓进度并安全生成每周复盘草稿。"""

import logging
from pathlib import Path

from .kb_search import IGNORED_DIRS


class OverwriteBlockedError(Exception):
    """目标文件已存在且未显式允许覆盖（缺少 --force）时抛出。"""


def _count_checkboxes(content: str) -> tuple[int, int]:
    done = 0
    todo = 0
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith(("- [x]", "- [X]")):
            done += 1
        elif line.startswith("- [ ]"):
            todo += 1
    return done, todo


def generate_weekly_draft(root_dir: Path, period_label: str) -> str:
    """汇总全仓任务完成度、知识卡片数与 AI 助手数，生成每周复盘 Markdown 草稿。"""
    resolved_root = root_dir.resolve()
    total_done = 0
    total_todo = 0
    task_files = 0

    for md_file in sorted(resolved_root.rglob("*.md")):
        rel_parts = md_file.relative_to(resolved_root).parts[:-1]
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        done, todo = _count_checkboxes(text)
        if done + todo > 0:
            task_files += 1
            total_done += done
            total_todo += todo

    total_tasks = total_done + total_todo
    rate = round((total_done / total_tasks) * 100, 1) if total_tasks else 0.0

    kb_dir = resolved_root / "02-knowledge"
    kb_cards = (
        len([p for p in kb_dir.glob("*.md") if p.name != "README.md"])
        if kb_dir.is_dir()
        else 0
    )

    assistants_dir = resolved_root / "03-assistants"
    assistants_count = (
        len([p for p in assistants_dir.glob("0*.md")])
        if assistants_dir.is_dir()
        else 0
    )

    return (
        f"## {period_label} 自动汇总草稿\n\n"
        "### 1. 本周量化快照（自动统计）\n"
        f"- 含任务文档数：{task_files} 个\n"
        f"- 任务完成统计：{total_done} / {total_tasks}（总完成率 {rate}%）\n"
        f"- 知识库沉淀卡片：{kb_cards} 篇\n"
        f"- 已就绪 AI 助手：{assistants_count} / 6 个\n\n"
        "### 2. 本周关键成果（请手动补充）\n"
        "- \n\n"
        "### 3. 卡点与下周最重要 3 件事\n"
        "1. \n"
        "2. \n"
        "3. \n"
    )


def write_weekly_draft(
    output_path: Path,
    content: str,
    *,
    dry_run: bool = False,
    force: bool = False,
    logger: logging.Logger | None = None,
) -> bool:
    """将周报草稿安全写入磁盘，支持 dry-run 与防静默覆盖检查。"""
    if dry_run:
        if logger:
            logger.info("[DRY-RUN] 预览写入周报草稿 %s，未修改磁盘", output_path)
        return False

    if output_path.exists() and not force:
        raise OverwriteBlockedError(
            f"目标文件已存在，已阻止覆盖: {output_path}（确认覆盖请传 --force）"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    if logger:
        logger.info("周报草稿已写入: %s", output_path)
    return True
