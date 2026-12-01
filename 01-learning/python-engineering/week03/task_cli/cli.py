"""argparse 命令行解析与执行入口。"""

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from .config import ConfigError, load_config
from .logger import setup_logger
from .reporter import ReportError, safe_write_report, scan_workspace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task_cli",
        description="My-AI-University Markdown 任务统计 CLI（支持 JSON 导出、日志与安全写入）",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="待扫描的根目录（默认自动定位仓库根目录，也可通过 MYAIU_ROOT 配置）",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        choices=("text", "json"),
        default=None,
        help="报告输出格式：text 或 json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="将报告写入指定文件路径（不传则仅打印到标准输出）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式：配合 --output 时只预览不写盘",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="允许覆盖已存在的 --output 目标文件（默认拒绝静默覆盖）",
    )
    parser.add_argument(
        "--include-empty",
        action="store_true",
        help="在报告中包含 0 任务的 Markdown 文件",
    )
    parser.add_argument(
        "--log-level",
        choices=("DEBUG", "INFO", "WARNING", "ERROR"),
        default=None,
        help="日志级别（默认 WARNING，可通过 MYAIU_LOG_LEVEL 配置）",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=None,
        help="可选本地审计日志文件路径（建议放在 logs/ 目录下）",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="指定 .env 配置文件路径（默认尝试读取 week03/.env）",
    )
    return parser


def run_cli(
    argv: Sequence[str] | None = None,
    *,
    default_root: Path | None = None,
) -> int:
    """解析参数、加载配置、执行扫描并返回进程退出码（0 成功，1 业务错误，2 配置错误）。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    resolved_default_root = default_root or Path(__file__).resolve().parents[4]
    env_file = args.env_file or (Path(__file__).resolve().parents[1] / ".env")

    try:
        config = load_config(
            default_root=resolved_default_root,
            env_file=env_file,
            cli_root=args.root,
            cli_format=args.output_format,
            cli_log_level=args.log_level,
            cli_output=args.output,
            cli_log_file=args.log_file,
            include_empty=args.include_empty,
            dry_run=args.dry_run,
            force=args.force,
        )
    except ConfigError as exc:
        print(f"[配置错误] {exc}", file=sys.stderr)
        return 2

    logger = setup_logger(level=config.log_level, log_file=config.log_file)

    try:
        report = scan_workspace(
            config.root_dir,
            include_empty=config.include_empty,
            logger=logger,
        )
        rendered = (
            report.render_json()
            if config.output_format == "json"
            else report.render_text()
        )

        if config.output_path is not None:
            written = safe_write_report(
                config.output_path,
                rendered,
                dry_run=config.dry_run,
                force=config.force,
                logger=logger,
            )
            if not written:
                print(f"[DRY-RUN] 目标路径: {config.output_path}（未实际写入）")
                print(rendered)
            else:
                print(f"报告已写入: {config.output_path}")
        else:
            print(rendered)
    except ReportError as exc:
        logger.error("执行失败: %s", exc)
        return 1

    return 0
