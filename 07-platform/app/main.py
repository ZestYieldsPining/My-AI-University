"""My-AI-University 2.0 FastAPI Web 服务入口。"""

from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .agent import PersonalUniversityAgent
from .config import PlatformConfig, load_platform_config
from .services import (
    get_overview_data,
    list_assistants_with_context,
    list_workspace_docs,
    read_workspace_doc,
    search_docs,
    toggle_daily_task,
)


class ToggleTaskRequest(BaseModel):
    line_number: int = Field(..., ge=1, description="00-console/daily-tasks.md 中的 1-based 行号")


class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="用户提问内容")


def create_app(
    repo_root: Path | None = None,
    *,
    config_override: PlatformConfig | None = None,
    agent_factory: Callable[[PlatformConfig], PersonalUniversityAgent] | None = None,
) -> FastAPI:
    """FastAPI 应用工厂函数（支持测试时传入 tmp_path 隔离工作区）。"""
    config = config_override or load_platform_config(repo_root=repo_root)
    resolved_root = config.repo_root
    static_dir = Path(__file__).resolve().parent / "static"

    application = FastAPI(
        title="My-AI-University 2.0 Workbench",
        description="个人 AI 大学生操作系统 — 学习看板、知识库、6 大助手与 Agent 实验室",
        version="2.0.0",
    )

    if static_dir.is_dir():
        application.mount("/static", StaticFiles(directory=static_dir), name="static")

    @application.get("/", include_in_schema=False)
    def serve_index() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    @application.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "workspace": resolved_root.name,
            "agent_mode": "llm" if config.llm_enabled else "local-tools",
        }

    @application.get("/api/overview")
    def api_overview() -> dict[str, Any]:
        return get_overview_data(resolved_root)

    @application.post("/api/tasks/toggle")
    def api_toggle_task(payload: ToggleTaskRequest) -> dict[str, Any]:
        try:
            return toggle_daily_task(resolved_root, payload.line_number)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @application.get("/api/documents")
    def api_documents() -> dict[str, Any]:
        docs = list_workspace_docs(resolved_root)
        return {"count": len(docs), "documents": docs}

    @application.get("/api/document")
    def api_document(path: str = Query(..., min_length=1)) -> dict[str, str]:
        try:
            return read_workspace_doc(resolved_root, path)
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @application.get("/api/assistants")
    def api_assistants() -> dict[str, Any]:
        items = list_assistants_with_context(resolved_root)
        return {"count": len(items), "assistants": items}

    @application.get("/api/search")
    def api_search(
        q: str = Query(..., min_length=1),
        limit: int = Query(15, ge=1, le=50),
    ) -> dict[str, Any]:
        hits = search_docs(resolved_root, q, limit=limit)
        return {"query": q, "count": len(hits), "hits": hits}

    @application.post("/api/agent/chat")
    def api_agent_chat(payload: AgentChatRequest) -> dict[str, Any]:
        agent = agent_factory(config) if agent_factory else PersonalUniversityAgent(config)
        return agent.chat(payload.message)

    return application


app = create_app()
