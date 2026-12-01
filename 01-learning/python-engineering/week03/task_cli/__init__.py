"""task_cli：具备配置管理、日志、JSON 导出与安全写盘能力的 CLI 包。"""

from .cli import build_parser, run_cli
from .config import AppConfig, ConfigError, load_config, parse_dotenv_file
from .logger import setup_logger
from .reporter import (
    FileTaskRecord,
    ReportError,
    ScanReport,
    UnsafeOverwriteError,
    safe_write_report,
    scan_workspace,
)

__all__ = [
    "AppConfig",
    "ConfigError",
    "FileTaskRecord",
    "ReportError",
    "ScanReport",
    "UnsafeOverwriteError",
    "build_parser",
    "load_config",
    "parse_dotenv_file",
    "run_cli",
    "safe_write_report",
    "scan_workspace",
    "setup_logger",
]
