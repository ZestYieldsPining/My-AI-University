"""12-Factor 风格配置管理：支持 CLI 参数 > 系统环境变量 > .env 文件 > 默认值。"""

from collections.abc import Mapping
from dataclasses import dataclass
import os
from pathlib import Path

VALID_LOG_LEVELS: frozenset[str] = frozenset({"DEBUG", "INFO", "WARNING", "ERROR"})
VALID_FORMATS: frozenset[str] = frozenset({"text", "json"})


class ConfigError(ValueError):
    """配置参数非法时抛出。"""


@dataclass(frozen=True)
class AppConfig:
    """应用运行配置（不可变）。"""

    root_dir: Path
    output_format: str = "text"
    log_level: str = "WARNING"
    output_path: Path | None = None
    log_file: Path | None = None
    include_empty: bool = False
    dry_run: bool = False
    force: bool = False

    def __post_init__(self) -> None:
        if self.output_format not in VALID_FORMATS:
            raise ConfigError(
                f"不支持的输出格式: {self.output_format}（可选: {sorted(VALID_FORMATS)}）"
            )
        if self.log_level not in VALID_LOG_LEVELS:
            raise ConfigError(
                f"不支持的日志级别: {self.log_level}（可选: {sorted(VALID_LOG_LEVELS)}）"
            )


def parse_dotenv_file(env_path: Path) -> dict[str, str]:
    """轻量解析 .env 文件（忽略空行和 # 注释，支持去除成对引号）。"""
    if not env_path.is_file():
        return {}

    values: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, raw_val = line.split("=", 1)
        key = key.strip()
        val = raw_val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in {"'", '"'}:
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def load_config(
    *,
    default_root: Path,
    env_file: Path | None = None,
    environ: Mapping[str, str] | None = None,
    cli_root: Path | None = None,
    cli_format: str | None = None,
    cli_log_level: str | None = None,
    cli_output: Path | None = None,
    cli_log_file: Path | None = None,
    include_empty: bool = False,
    dry_run: bool = False,
    force: bool = False,
) -> AppConfig:
    """按优先级合并配置：CLI > 系统环境变量 > .env 文件 > 默认值。"""
    file_env = parse_dotenv_file(env_file) if env_file is not None else {}
    sys_env = os.environ if environ is None else environ

    def get_setting(key: str, default: str | None = None) -> str | None:
        if key in sys_env and sys_env[key].strip():
            return sys_env[key].strip()
        if key in file_env and file_env[key].strip():
            return file_env[key].strip()
        return default

    raw_root = str(cli_root) if cli_root is not None else get_setting("MYAIU_ROOT")
    root_dir = Path(raw_root) if raw_root else default_root

    output_format = (
        cli_format or get_setting("MYAIU_OUTPUT_FORMAT", "text") or "text"
    ).lower()
    log_level = (
        cli_log_level or get_setting("MYAIU_LOG_LEVEL", "WARNING") or "WARNING"
    ).upper()

    raw_log_file = (
        str(cli_log_file) if cli_log_file is not None else get_setting("MYAIU_LOG_FILE")
    )
    log_file = Path(raw_log_file) if raw_log_file else None

    return AppConfig(
        root_dir=root_dir,
        output_format=output_format,
        log_level=log_level,
        output_path=cli_output,
        log_file=log_file,
        include_empty=include_empty,
        dry_run=dry_run,
        force=force,
    )
