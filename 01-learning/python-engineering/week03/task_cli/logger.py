"""标准库 logging 配置模块：输出到 stderr 与可选本地审计日志文件。"""

import logging
from pathlib import Path
import sys

LOGGER_NAME = "myaiu.task_cli"
LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def setup_logger(level: str = "WARNING", log_file: Path | None = None) -> logging.Logger:
    """配置并返回独立 Logger（不会重复叠加 Handler，避免日志重复打印）。"""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(getattr(logging, level.upper(), logging.WARNING))
    logger.propagate = False

    # 清理旧 Handler，防止多次调用或单元测试中重复写日志
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)

    formatter = logging.Formatter(LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    # 日志默认输出到 stderr，确保 stdout 只保留干净的业务数据（如纯 JSON 可被管道重定向）
    stream_handler = logging.StreamHandler(sys.stderr)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
