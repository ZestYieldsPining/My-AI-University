"""Week 2 CLI 入口：扫描整个 My-AI-University 仓库并打印任务进度看板。"""

from pathlib import Path
import sys

from task_tracker import TaskTrackerError, WorkspaceScanner


def main() -> int:
    repo_root = Path(__file__).resolve().parents[3]
    scanner = WorkspaceScanner()

    try:
        report = scanner.scan(repo_root)
    except TaskTrackerError as exc:
        print(f"[错误] 扫描失败: {exc}", file=sys.stderr)
        return 1

    print(f"=== My-AI-University 任务看板（{report.root.name}）===")
    for item in report.files:
        s = item.summary
        rel = item.relative_path.as_posix()
        print(
            f"- {rel:<40} "
            f"已完成: {s.done:>2} | 未完成: {s.todo:>2} | 完成率: {s.completion_rate:>5.1f}%"
        )

    total = report.total_summary
    print("-" * 78)
    print(
        f"总计 ({len(report.files)} 个含任务文档) | "
        f"已完成: {total.done} | 未完成: {total.todo} | "
        f"总任务: {total.total} | 总完成率: {total.completion_rate}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
