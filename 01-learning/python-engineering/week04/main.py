"""Week 4 CLI：查询 GitHub 公开仓库概况。

用法示例（在 d:\\My-aiiuniversity 执行）：
    .\\.venv\\Scripts\\python.exe 01-learning/python-engineering/week04/main.py \\
        python/cpython fastapi/fastapi
"""

import argparse
import logging
import sys

from http_toolkit import (
    GITHUB_API_BASE,
    HttpToolkitError,
    JsonHttpClient,
    RetryPolicy,
    build_auth_headers,
    fetch_repo_summary,
)


def parse_repo_spec(spec: str) -> tuple[str, str]:
    parts = spec.strip().split("/")
    if len(parts) != 2 or not all(parts):
        raise argparse.ArgumentTypeError(f"仓库格式应为 owner/repo，收到: {spec}")
    return parts[0], parts[1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="查询 GitHub 公开仓库概况（带超时与重试）")
    parser.add_argument("repos", nargs="+", type=parse_repo_spec, help="一个或多个 owner/repo")
    parser.add_argument("--timeout", type=float, default=10.0, help="单次请求超时秒数")
    parser.add_argument("--retries", type=int, default=3, help="最大尝试次数")
    parser.add_argument(
        "--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="WARNING"
    )
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=args.log_level,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        stream=sys.stderr,
    )

    failures = 0
    with JsonHttpClient(
        base_url=GITHUB_API_BASE,
        timeout=args.timeout,
        retry_policy=RetryPolicy(max_attempts=args.retries),
        headers=build_auth_headers(),
    ) as client:
        for owner, repo in args.repos:
            try:
                print(fetch_repo_summary(client, owner, repo).render_text())
            except HttpToolkitError as exc:
                failures += 1
                print(f"[失败] {owner}/{repo}: {exc}", file=sys.stderr)

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
