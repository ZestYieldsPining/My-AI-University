"""个人知识库跨目录 Markdown 关键词检索引擎。"""

from dataclasses import dataclass
from pathlib import Path

IGNORED_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "logs"}
)


@dataclass(frozen=True)
class SearchHit:
    """单条知识库命中结果。"""

    path: str
    line_number: int
    snippet: str


def search_markdown(
    root_dir: Path,
    query: str,
    *,
    limit: int = 15,
) -> list[SearchHit]:
    """在 root_dir 下的所有非忽略 .md 文件中执行大小写不敏感检索。"""
    cleaned = query.strip().lower()
    if not cleaned or limit < 1 or not root_dir.is_dir():
        return []

    resolved_root = root_dir.resolve()
    hits: list[SearchHit] = []

    for md_file in sorted(resolved_root.rglob("*.md")):
        rel_parts = md_file.relative_to(resolved_root).parts[:-1]
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue

        rel_path = md_file.relative_to(resolved_root).as_posix()
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            if cleaned in raw_line.lower():
                snippet = raw_line.strip()
                if len(snippet) > 140:
                    snippet = snippet[:137] + "..."
                hits.append(SearchHit(path=rel_path, line_number=line_no, snippet=snippet))
                if len(hits) >= limit:
                    return hits
    return hits
