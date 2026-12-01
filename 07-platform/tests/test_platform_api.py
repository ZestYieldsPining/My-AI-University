"""07-platform FastAPI 接口与 Agent Tool-Calling 离线测试套件。"""

import json
from pathlib import Path

from app.agent import PersonalUniversityAgent
from app.config import PlatformConfig
from app.main import create_app
from fastapi.testclient import TestClient
import httpx


def _build_mock_workspace(root: Path) -> Path:
    (root / "00-console").mkdir(parents=True)
    (root / "00-console" / "PROFILE.md").write_text(
        "# 个人画像\n目标：大厂 AI Agent 工程师\n", encoding="utf-8"
    )
    (root / "00-console" / "daily-tasks.md").write_text(
        "# 每日任务\n\n## 2026-12-01\n- [x] 已完成项\n- [ ] 待办项\n", encoding="utf-8"
    )
    (root / "01-learning" / "dsa").mkdir(parents=True)
    (root / "02-knowledge").mkdir()
    (root / "02-knowledge" / "retry.md").write_text(
        "# 重试机制\n使用指数退避处理 429 限流。\n", encoding="utf-8"
    )
    (root / "03-assistants").mkdir()
    (root / "03-assistants" / "01-coding-mentor.md").write_text(
        "# 助手一：编程学习导师\n- **推荐主用平台**：Gemini Pro\n"
        "- **职责边界**：Python 工程化\n\n```markdown\n你是编程导师\n```\n",
        encoding="utf-8",
    )
    return root


def test_health_overview_and_toggle_task(tmp_path: Path) -> None:
    ws = _build_mock_workspace(tmp_path)
    client = TestClient(create_app(ws))

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    overview = client.get("/api/overview").json()
    assert overview["summary"]["done"] == 1
    assert overview["summary"]["todo"] == 1
    assert overview["assets"]["knowledge_cards"] == 1
    assert overview["assets"]["assistants"] == 1

    todo_item = next(i for i in overview["daily"]["items"] if not i["done"])
    toggled = client.post("/api/tasks/toggle", json={"line_number": todo_item["line_number"]})
    assert toggled.status_code == 200
    assert toggled.json()["done"] is True
    assert (ws / "logs" / "platform.log").is_file()

    bad_toggle = client.post("/api/tasks/toggle", json={"line_number": 1})
    assert bad_toggle.status_code == 400


def test_documents_search_and_path_traversal_guard(tmp_path: Path) -> None:
    ws = _build_mock_workspace(tmp_path)
    (ws / ".git").mkdir()
    (ws / ".git" / "config.md").write_text("# secret", encoding="utf-8")

    client = TestClient(create_app(ws))
    docs_resp = client.get("/api/documents").json()
    paths = [d["path"] for d in docs_resp["documents"]]
    assert "02-knowledge/retry.md" in paths
    assert ".git/config.md" not in paths

    doc_resp = client.get("/api/document", params={"path": "02-knowledge/retry.md"})
    assert doc_resp.status_code == 200
    assert "指数退避" in doc_resp.json()["content"]

    # 防路径穿越与敏感目录拦截
    assert client.get("/api/document", params={"path": "../secret.md"}).status_code == 403
    assert client.get("/api/document", params={"path": ".git/config.md"}).status_code == 403

    search_resp = client.get("/api/search", params={"q": "指数退避"}).json()
    assert search_resp["count"] == 1
    assert search_resp["hits"][0]["path"] == "02-knowledge/retry.md"


def test_assistants_combine_profile_context(tmp_path: Path) -> None:
    ws = _build_mock_workspace(tmp_path)
    client = TestClient(create_app(ws))

    data = client.get("/api/assistants").json()
    assert data["count"] == 1
    first = data["assistants"][0]
    assert "大厂 AI Agent 工程师" in first["combined_prompt"]
    assert "你是编程导师" in first["combined_prompt"]


def test_agent_local_tools_mode(tmp_path: Path) -> None:
    ws = _build_mock_workspace(tmp_path)
    cfg = PlatformConfig(repo_root=ws, llm_api_key="")
    client = TestClient(create_app(config_override=cfg))

    res1 = client.post("/api/agent/chat", json={"message": "查看我的任务进度"}).json()
    assert res1["mode"] == "local-tools"
    assert res1["tool_calls"][0]["tool"] == "get_workspace_overview"
    assert "1 / 2" in res1["reply"]

    res2 = client.post("/api/agent/chat", json={"message": "检索指数退避"}).json()
    assert res2["tool_calls"][0]["tool"] == "search_knowledge_base"
    assert "retry.md" in res2["reply"]


def test_agent_llm_tool_calling_loop_with_mock_transport(tmp_path: Path) -> None:
    ws = _build_mock_workspace(tmp_path)
    turn = {"n": 0}

    def mock_llm_handler(request: httpx.Request) -> httpx.Response:
        turn["n"] += 1
        body = json.loads(request.content.decode("utf-8"))
        if turn["n"] == 1:
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": None,
                                "tool_calls": [
                                    {
                                        "id": "call_1",
                                        "type": "function",
                                        "function": {
                                            "name": "search_knowledge_base",
                                            "arguments": json.dumps({"query": "指数退避"}),
                                        },
                                    }
                                ],
                            }
                        }
                    ]
                },
            )
        # 第二轮应已包含 role="tool" 的真实检索结果
        assert any(m.get("role") == "tool" for m in body["messages"])
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "根据 02-knowledge/retry.md，需用指数退避处理 429。",
                        }
                    }
                ]
            },
        )

    cfg = PlatformConfig(
        repo_root=ws,
        llm_api_key="test-key",
        llm_base_url="https://mock.llm.local/v1",
        llm_model="mock-model",
    )
    app = create_app(
        config_override=cfg,
        agent_factory=lambda c: PersonalUniversityAgent(
            c, transport=httpx.MockTransport(mock_llm_handler)
        ),
    )
    client = TestClient(app)

    resp = client.post("/api/agent/chat", json={"message": "怎么处理 429？"}).json()
    assert resp["mode"] == "llm"
    assert len(resp["tool_calls"]) == 1
    assert resp["tool_calls"][0]["tool"] == "search_knowledge_base"
    assert "retry.md" in resp["reply"]
