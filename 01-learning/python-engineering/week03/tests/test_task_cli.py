"""Week 3 task_cli 单元测试套件（配置优先级、JSON、日志、安全写入、CLI）。"""

import json
from pathlib import Path

import pytest

from task_cli import (
    ConfigError,
    UnsafeOverwriteError,
    load_config,
    parse_dotenv_file,
    run_cli,
    safe_write_report,
)


def test_dotenv_parsing_and_config_priority(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# 注释行应被忽略\n"
        'MYAIU_LOG_LEVEL="INFO"\n'
        "MYAIU_OUTPUT_FORMAT='json'\n",
        encoding="utf-8",
    )

    parsed = parse_dotenv_file(env_file)
    assert parsed == {"MYAIU_LOG_LEVEL": "INFO", "MYAIU_OUTPUT_FORMAT": "json"}

    # 优先级验证：CLI > 系统环境变量 > .env > 默认值
    cfg = load_config(
        default_root=tmp_path,
        env_file=env_file,
        environ={"MYAIU_LOG_LEVEL": "DEBUG"},
        cli_format="text",
    )
    assert cfg.log_level == "DEBUG"  # 系统环境变量覆盖 .env
    assert cfg.output_format == "text"  # CLI 参数覆盖 .env

    with pytest.raises(ConfigError, match="不支持的日志级别"):
        load_config(default_root=tmp_path, environ={}, cli_log_level="VERBOSE")


def test_safe_write_report_dry_run_and_overwrite_guard(tmp_path: Path) -> None:
    out_file = tmp_path / "reports" / "tasks.json"

    # 1. dry-run 不创建文件
    written = safe_write_report(out_file, '{"ok": true}', dry_run=True)
    assert written is False
    assert not out_file.exists()

    # 2. 首次写入成功
    written = safe_write_report(out_file, '{"version": 1}')
    assert written is True
    assert out_file.is_file()

    # 3. 已存在文件默认禁止静默覆盖
    with pytest.raises(UnsafeOverwriteError, match="已阻止静默覆盖"):
        safe_write_report(out_file, '{"version": 2}')
    assert '"version": 1' in out_file.read_text(encoding="utf-8")

    # 4. 传入 force=True 才允许覆盖
    written = safe_write_report(out_file, '{"version": 2}', force=True)
    assert written is True
    assert '"version": 2' in out_file.read_text(encoding="utf-8")


def test_cli_json_stdout_is_valid_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "tasks.md").write_text("- [x] 完成项\n- [ ] 待办项\n", encoding="utf-8")

    exit_code = run_cli(
        ["--root", str(tmp_path), "--format", "json", "--log-level", "INFO"]
    )
    assert exit_code == 0

    captured = capsys.readouterr()
    # 日志写入 stderr，保证 stdout 是可被管道直接解析的纯 JSON
    payload = json.loads(captured.out)
    assert payload["summary"] == {
        "file_count": 1,
        "done": 1,
        "todo": 1,
        "total": 2,
        "completion_rate": 50.0,
    }
    assert "开始扫描目录" in captured.err


def test_cli_writes_json_file_and_audit_log(tmp_path: Path) -> None:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "notes.md").write_text("- [x] A\n- [x] B\n", encoding="utf-8")

    out_json = tmp_path / "out" / "report.json"
    log_file = tmp_path / "logs" / "audit.log"

    # 首次导出成功
    code = run_cli(
        [
            "--root",
            str(workspace),
            "--format",
            "json",
            "--output",
            str(out_json),
            "--log-level",
            "INFO",
            "--log-file",
            str(log_file),
        ]
    )
    assert code == 0
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert data["summary"]["completion_rate"] == 100.0
    assert "报告已安全写入" in log_file.read_text(encoding="utf-8")

    # 再次导出不加 --force 必须失败（退出码 1），防止静默覆盖
    blocked_code = run_cli(
        [
            "--root",
            str(workspace),
            "--format",
            "json",
            "--output",
            str(out_json),
        ]
    )
    assert blocked_code == 1

    # 加上 --force 后成功覆盖
    forced_code = run_cli(
        [
            "--root",
            str(workspace),
            "--format",
            "json",
            "--output",
            str(out_json),
            "--force",
        ]
    )
    assert forced_code == 0
