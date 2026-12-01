"""业务层：查询 GitHub 公开仓库概况（为作品集与技术调研积累工具）。

分层原则：client.py 只关心“如何可靠地发请求”，本模块只关心“GitHub 数据长什么样”。
"""

from dataclasses import dataclass
import os
from typing import Any

from .client import JsonHttpClient
from .exceptions import InvalidResponseError

GITHUB_API_BASE = "https://api.github.com"


@dataclass(frozen=True)
class RepoSummary:
    """GitHub 仓库概况。"""

    full_name: str
    description: str
    language: str
    stars: int
    forks: int
    open_issues: int
    html_url: str

    @classmethod
    def from_api(cls, data: Any) -> "RepoSummary":
        """把 GitHub API 原始 JSON 转换为强类型对象，并校验关键字段。"""
        if not isinstance(data, dict):
            raise InvalidResponseError("GitHub 响应应为 JSON 对象")
        try:
            return cls(
                full_name=str(data["full_name"]),
                description=str(data.get("description") or "（无描述）"),
                language=str(data.get("language") or "未知"),
                stars=int(data["stargazers_count"]),
                forks=int(data["forks_count"]),
                open_issues=int(data["open_issues_count"]),
                html_url=str(data["html_url"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidResponseError(f"GitHub 响应缺少必要字段: {exc}") from exc

    def render_text(self) -> str:
        return (
            f"{self.full_name}  [{self.language}]\n"
            f"  {self.description}\n"
            f"  Stars: {self.stars:,} | Forks: {self.forks:,} | Open Issues: {self.open_issues:,}\n"
            f"  {self.html_url}"
        )


def build_auth_headers(environ: dict[str, str] | None = None) -> dict[str, str]:
    """从环境变量 GITHUB_TOKEN 读取可选令牌（绝不硬编码、绝不写进仓库）。"""
    env = os.environ if environ is None else environ
    token = env.get("GITHUB_TOKEN", "").strip()
    return {"Authorization": f"Bearer {token}"} if token else {}


def fetch_repo_summary(client: JsonHttpClient, owner: str, repo: str) -> RepoSummary:
    """查询单个公开仓库概况。"""
    data = client.get_json(f"/repos/{owner}/{repo}")
    return RepoSummary.from_api(data)
