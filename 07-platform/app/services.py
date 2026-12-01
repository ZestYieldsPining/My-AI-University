"""工作区核心业务服务（与 FastAPI 路由解耦，可供 API 与 Agent 共同复用）。"""

from datetime import UTC, datetime
from pathlib import Path
import re
from typing import Any

IGNORED_DIRS: frozenset[str] = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "logs"}
)

GROUP_LABELS: dict[str, str] = {
    ".": "根目录与指南",
    "00-console": "00 总控制台",
    "01-learning": "01 学习执行中心",
    "02-knowledge": "02 长期知识库",
    "03-assistants": "03 AI 助手中心",
    "04-planning": "04 大学成长规划",
    "05-projects": "05 作品集中心",
    "06-automation": "06 自动化中心",
    "07-platform": "07 Web 平台文档",
}


def _is_ignored(rel_path: Path) -> bool:
    return any(part in IGNORED_DIRS for part in rel_path.parts[:-1])


def _count_tasks_in_text(content: str) -> tuple[int, int]:
    done = 0
    todo = 0
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if line.startswith(("- [x]", "- [X]")):
            done += 1
        elif line.startswith("- [ ]"):
            todo += 1
    return done, todo


def _extract_top_daily_tasks(daily_file: Path) -> dict[str, Any]:
    """解析 00-console/daily-tasks.md 中最新日期区块的任务列表与行号。"""
    if not daily_file.is_file():
        return {"date_label": "暂无每日任务", "items": []}

    lines = daily_file.read_text(encoding="utf-8").splitlines()
    date_label = "当前任务"
    in_first_section = False
    items: list[dict[str, Any]] = []

    for line_no, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if stripped.startswith("## "):
            if in_first_section:
                break
            in_first_section = True
            date_label = stripped[3:].strip()
            continue

        if not in_first_section and "## " in "\n".join(lines):
            continue

        if stripped.startswith(("- [x]", "- [X]")):
            items.append(
                {"line_number": line_no, "text": stripped[5:].strip(), "done": True}
            )
        elif stripped.startswith("- [ ]"):
            items.append(
                {"line_number": line_no, "text": stripped[5:].strip(), "done": False}
            )

    return {"date_label": date_label, "items": items}


def get_overview_data(repo_root: Path) -> dict[str, Any]:
    """统计全仓任务完成度、各模块资产数量及最新每日任务列表。"""
    resolved_root = repo_root.resolve()
    file_stats: list[dict[str, Any]] = []
    total_done = 0
    total_todo = 0

    for md_file in sorted(resolved_root.rglob("*.md")):
        rel = md_file.relative_to(resolved_root)
        if _is_ignored(rel):
            continue
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        done, todo = _count_tasks_in_text(text)
        if done + todo > 0:
            total_done += done
            total_todo += todo
            total = done + todo
            file_stats.append(
                {
                    "path": rel.as_posix(),
                    "done": done,
                    "todo": todo,
                    "total": total,
                    "completion_rate": round((done / total) * 100, 1),
                }
            )

    total_tasks = total_done + total_todo
    overall_rate = round((total_done / total_tasks) * 100, 1) if total_tasks else 0.0

    kb_dir = resolved_root / "02-knowledge"
    knowledge_cards = (
        len([p for p in kb_dir.glob("*.md") if p.name != "README.md"])
        if kb_dir.is_dir()
        else 0
    )

    assistants_dir = resolved_root / "03-assistants"
    assistants_count = (
        len(list(assistants_dir.glob("0*.md"))) if assistants_dir.is_dir() else 0
    )

    learning_dir = resolved_root / "01-learning"
    learning_modules = (
        len([p for p in learning_dir.iterdir() if p.is_dir() and p.name != "__pycache__"])
        if learning_dir.is_dir()
        else 0
    )

    daily_section = _extract_top_daily_tasks(resolved_root / "00-console" / "daily-tasks.md")

    return {
        "workspace": resolved_root.name,
        "summary": {
            "done": total_done,
            "todo": total_todo,
            "total": total_tasks,
            "completion_rate": overall_rate,
            "file_count": len(file_stats),
        },
        "assets": {
            "knowledge_cards": knowledge_cards,
            "assistants": assistants_count,
            "learning_modules": learning_modules,
        },
        "files": file_stats,
        "daily": daily_section,
    }


def toggle_daily_task(repo_root: Path, line_number: int) -> dict[str, Any]:
    """切换 00-console/daily-tasks.md 指定行号任务的完成状态，并写入审计日志。"""
    resolved_root = repo_root.resolve()
    daily_file = resolved_root / "00-console" / "daily-tasks.md"
    if not daily_file.is_file():
        raise FileNotFoundError("未找到 00-console/daily-tasks.md")

    lines = daily_file.read_text(encoding="utf-8").splitlines()
    if line_number < 1 or line_number > len(lines):
        raise ValueError(f"行号超出范围: {line_number}")

    target_idx = line_number - 1
    raw_line = lines[target_idx]
    stripped = raw_line.lstrip()
    indent = raw_line[: len(raw_line) - len(stripped)]

    if stripped.startswith("- [ ]"):
        new_done = True
        updated_line = f"{indent}- [x]{stripped[5:]}"
    elif stripped.startswith(("- [x]", "- [X]")):
        new_done = False
        updated_line = f"{indent}- [ ]{stripped[5:]}"
    else:
        raise ValueError(f"第 {line_number} 行不是可切换的 Markdown 任务复选框")

    lines[target_idx] = updated_line
    daily_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 写入平台操作审计日志（logs/ 已被 .gitignore 隔离）
    log_dir = resolved_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(UTC).astimezone().isoformat(timespec="seconds")
    state_text = "done" if new_done else "todo"
    with (log_dir / "platform.log").open("a", encoding="utf-8") as fp:
        fp.write(f"{ts} | TOGGLE_TASK | line={line_number} | state={state_text}\n")

    return {"line_number": line_number, "done": new_done, "line": updated_line}


def _extract_title(content: str, fallback: str) -> str:
    for line in content.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return fallback


def list_workspace_docs(repo_root: Path) -> list[dict[str, str]]:
    """列出全仓非忽略目录中的所有 Markdown 文档。"""
    resolved_root = repo_root.resolve()
    docs: list[dict[str, str]] = []

    for md_file in sorted(resolved_root.rglob("*.md")):
        rel = md_file.relative_to(resolved_root)
        if _is_ignored(rel):
            continue
        rel_str = rel.as_posix()
        top_dir = rel.parts[0] if len(rel.parts) > 1 else "."
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        docs.append(
            {
                "path": rel_str,
                "group": GROUP_LABELS.get(top_dir, top_dir),
                "title": _extract_title(text, md_file.stem),
            }
        )
    return docs


def read_workspace_doc(repo_root: Path, rel_path: str) -> dict[str, str]:
    """安全读取工作区内指定的 Markdown 文档（严格防范路径穿越与敏感目录访问）。"""
    cleaned = rel_path.strip()
    if not cleaned:
        raise ValueError("文档路径不能为空")

    resolved_root = repo_root.resolve()
    candidate = (resolved_root / cleaned).resolve()

    if not candidate.is_relative_to(resolved_root):
        raise PermissionError("拒绝访问工作区目录之外的路径")

    rel = candidate.relative_to(resolved_root)
    if _is_ignored(rel) or any(part.startswith(".") for part in rel.parts[:-1]):
        raise PermissionError("拒绝访问受保护或隐藏目录中的文件")
    if candidate.suffix.lower() != ".md":
        raise PermissionError("仅允许读取 Markdown (.md) 文档")
    if not candidate.is_file():
        raise FileNotFoundError(f"文档不存在: {rel.as_posix()}")

    content = candidate.read_text(encoding="utf-8")
    return {
        "path": rel.as_posix(),
        "title": _extract_title(content, candidate.stem),
        "content": content,
    }


def list_assistants_with_context(repo_root: Path) -> list[dict[str, str]]:
    """读取所有助手 Prompt，并拼接最新 PROFILE.md 生成一键可用提示词。"""
    resolved_root = repo_root.resolve()
    profile_path = resolved_root / "00-console" / "PROFILE.md"
    profile_text = (
        profile_path.read_text(encoding="utf-8").strip()
        if profile_path.is_file()
        else "（尚未建立 00-console/PROFILE.md）"
    )

    assistants_dir = resolved_root / "03-assistants"
    if not assistants_dir.is_dir():
        return []

    prompt_pattern = re.compile(r"```markdown\s*\n(.*?)\n```", re.DOTALL)
    items: list[dict[str, str]] = []

    for md_file in sorted(assistants_dir.glob("0*.md")):
        raw = md_file.read_text(encoding="utf-8")
        title = _extract_title(raw, md_file.stem)
        match = prompt_pattern.search(raw)
        system_prompt = match.group(1).strip() if match else raw.strip()

        platform_match = re.search(r"\*\*推荐主用平台\*\*[:：]\s*(.+)", raw)
        boundary_match = re.search(r"\*\*职责边界\*\*[:：]\s*(.+)", raw)

        combined = (
            f"# 共享个人上下文（来自 00-console/PROFILE.md）\n\n"
            f"{profile_text}\n\n"
            f"---\n\n"
            f"# 助手角色指令（{title}）\n\n"
            f"{system_prompt}"
        )

        platform = (
            platform_match.group(1).strip() if platform_match else "Gemini / ChatGPT"
        )
        items.append(
            {
                "id": md_file.stem,
                "path": md_file.relative_to(resolved_root).as_posix(),
                "title": title,
                "platform": platform,
                "boundary": boundary_match.group(1).strip() if boundary_match else "",
                "system_prompt": system_prompt,
                "combined_prompt": combined,
            }
        )

    return items


def search_docs(repo_root: Path, query: str, limit: int = 15) -> list[dict[str, Any]]:
    """全仓 Markdown 关键词检索。"""
    cleaned = query.strip().lower()
    if not cleaned or limit < 1:
        return []

    resolved_root = repo_root.resolve()
    results: list[dict[str, Any]] = []

    for md_file in sorted(resolved_root.rglob("*.md")):
        rel = md_file.relative_to(resolved_root)
        if _is_ignored(rel):
            continue
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            if cleaned in raw_line.lower():
                snippet = raw_line.strip()
                if len(snippet) > 140:
                    snippet = snippet[:137] + "..."
                results.append(
                    {
                        "path": rel.as_posix(),
                        "line_number": line_no,
                        "snippet": snippet,
                    }
                )
                if len(results) >= limit:
                    return results
    return results
