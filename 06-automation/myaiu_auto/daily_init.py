"""幂等地为 daily-tasks.md 插入当日任务模板区块。"""

import logging
from pathlib import Path

DAILY_BLOCK_TEMPLATE = """## {target_date}

### 今日核心任务
- [ ] 完成 1 项核心编程 / 工程化推进
- [ ] 每日英语（15–30 分钟）并在 `01-learning/english/daily-log.md` 记录 3 个表达
- [ ] 推进 1 道算法高频题或 1 篇知识卡片总结
"""


def init_daily_section(
    daily_file: Path,
    target_date: str,
    *,
    dry_run: bool = False,
    logger: logging.Logger | None = None,
) -> bool:
    """若 daily_file 中尚不存在 `## {target_date}`，则在顶部插入新模板区块。

    返回值：True 表示已实际写入新区块；False 表示已存在或处于 dry_run 预览模式。
    """
    existing = daily_file.read_text(encoding="utf-8") if daily_file.is_file() else ""
    marker = f"## {target_date}"
    if marker in existing:
        if logger:
            logger.info("日期区块已存在，跳过写入（幂等）: %s", marker)
        return False

    block = DAILY_BLOCK_TEMPLATE.format(target_date=target_date).strip()

    if not existing.strip():
        new_content = f"# 每日任务\n\n{block}\n"
    else:
        lines = existing.splitlines()
        insert_idx = 0
        for idx, line in enumerate(lines):
            if line.startswith("## "):
                insert_idx = idx
                break
        else:
            insert_idx = len(lines)

        before = "\n".join(lines[:insert_idx]).rstrip()
        after = "\n".join(lines[insert_idx:]).lstrip()
        if before and after:
            new_content = f"{before}\n\n{block}\n\n---\n\n{after}\n"
        elif before:
            new_content = f"{before}\n\n{block}\n"
        else:
            new_content = f"{block}\n\n---\n\n{after}\n"

    if dry_run:
        if logger:
            logger.info("[DRY-RUN] 预览向 %s 插入 %s，未修改磁盘", daily_file, marker)
        return False

    daily_file.parent.mkdir(parents=True, exist_ok=True)
    daily_file.write_text(new_content, encoding="utf-8")
    if logger:
        logger.info("已向 %s 插入日期区块: %s", daily_file, marker)
    return True
