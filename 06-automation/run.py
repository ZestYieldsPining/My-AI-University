"""06-automation 统一命令行入口。"""

import argparse
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
import sys

from myaiu_auto import (
    OverwriteBlockedError,
    generate_weekly_draft,
    get_audit_logger,
    init_daily_section,
    search_markdown,
    write_weekly_draft,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="myaiu-auto",
        description="My-AI-University 2.0 安全本地自动化工具（支持 dry-run 与审计日志）",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="仓库根目录（默认自动定位）",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=None,
        help="可选审计日志文件路径（如 logs/automation.log）",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    daily_p = subparsers.add_parser("daily-init", help="幂等创建当日任务区块")
    daily_p.add_argument(
        "--date",
        default=datetime.now().strftime("%Y-%m-%d"),
        help="目标日期，格式 YYYY-MM-DD（默认今天）",
    )
    daily_p.add_argument("--dry-run", action="store_true", help="只预览不修改磁盘")

    weekly_p = subparsers.add_parser("weekly-summary", help="生成每周复盘统计草稿")
    weekly_p.add_argument(
        "--period",
        default=datetime.now().strftime("%Y-W%W"),
        help="周期标签，如 2026-W49",
    )
    weekly_p.add_argument("--output", type=Path, default=None, help="可选输出文件路径")
    weekly_p.add_argument("--dry-run", action="store_true", help="只预览不写盘")
    weekly_p.add_argument("--force", action="store_true", help="允许覆盖已存在文件")

    search_p = subparsers.add_parser("kb-search", help="检索全仓 Markdown 知识与笔记")
    search_p.add_argument("query", help="搜索关键词")
    search_p.add_argument("--limit", type=int, default=15, help="最多返回条数")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = (args.root or Path(__file__).resolve().parents[1]).resolve()
    logger = get_audit_logger(args.log_file)

    if args.command == "daily-init":
        daily_file = repo_root / "00-console" / "daily-tasks.md"
        changed = init_daily_section(
            daily_file, args.date, dry_run=args.dry_run, logger=logger
        )
        if args.dry_run:
            print(f"[DRY-RUN] 将在 {daily_file} 检查/插入 `## {args.date}`")
        elif changed:
            print(f"已创建今日任务区块: ## {args.date}")
        else:
            print(f"日期区块已存在，未做改动: ## {args.date}")
        return 0

    if args.command == "weekly-summary":
        draft = generate_weekly_draft(repo_root, args.period)
        if args.output is None:
            print(draft)
            return 0
        try:
            written = write_weekly_draft(
                args.output,
                draft,
                dry_run=args.dry_run,
                force=args.force,
                logger=logger,
            )
        except OverwriteBlockedError as exc:
            print(f"[已拦截] {exc}", file=sys.stderr)
            return 1
        if not written:
            print(f"[DRY-RUN] 目标路径: {args.output}\n\n{draft}")
        else:
            print(f"周报草稿已写入: {args.output}")
        return 0

    if args.command == "kb-search":
        hits = search_markdown(repo_root, args.query, limit=args.limit)
        if not hits:
            print(f"未检索到包含 `{args.query}` 的 Markdown 记录。")
            return 0
        print(f"共命中 {len(hits)} 条（关键词: {args.query}）：")
        for hit in hits:
            print(f"- {hit.path}:{hit.line_number} | {hit.snippet}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
