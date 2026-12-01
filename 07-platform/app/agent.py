"""个人 AI Agent 引擎原型：内置 Tool Calling 闭环与离线本地工具兜底。

学习导读（建议搭配 02-knowledge/rag-and-tool-calling-basics.md 精读）：
1. TOOLS_SCHEMA 用标准 JSON Schema 向模型声明“有哪些工具、参数怎么传”。
2. 未配置 LLM_API_KEY 时，自动运行在 local-tools 模式（本地意图路由 + 真实工具执行），
   让你无需花钱买 Key 也能直观观察 Tool Call 调用轨迹。
3. 配置 LLM_API_KEY 后，自动切换为真实 LLM Tool Calling 循环（最多 max_steps 轮防死循环）。
4. 二次开发扩展点：目前所有工具均为“只读”；若要新增写工具（如自动加任务），
   必须先设计 confirmation_required 人工确认拦截！
"""

import json
from typing import Any

import httpx

from .config import PlatformConfig
from .services import get_overview_data, read_workspace_doc, search_docs

TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_workspace_overview",
            "description": "获取 My-AI-University 仓库当前总任务进度、完成率及资产统计。",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "在个人知识库与全部 Markdown 笔记中检索包含关键词的段落。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "要检索的中文或英文关键词"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_markdown_doc",
            "description": "读取指定相对路径的 Markdown 文档正文（如 00-console/PROFILE.md）。",
            "parameters": {
                "type": "object",
                "properties": {
                    "rel_path": {"type": "string", "description": "相对于仓库根目录的路径"}
                },
                "required": ["rel_path"],
            },
        },
    },
]

AGENT_SYSTEM_PROMPT = (
    "你是 My-AI-University 2.0 个人 AI Agent 助手。"
    "回答用户关于学习进度、目标规划或知识库笔记的问题时，优先调用可用工具获取真实依据，"
    "严禁编造仓库里不存在的数据；引用知识库内容时请给出对应文件路径。"
)


class PersonalUniversityAgent:
    """支持离线 local-tools 演示与在线 OpenAI 兼容 Tool Calling 的个人 Agent。"""

    def __init__(
        self,
        config: PlatformConfig,
        *,
        transport: httpx.BaseTransport | None = None,
        max_steps: int = 3,
    ) -> None:
        self.config = config
        self.repo_root = config.repo_root
        self._transport = transport
        self.max_steps = max_steps

    def execute_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """在本地安全执行只读工具，返回可序列化的结构化结果。"""
        if name == "get_workspace_overview":
            overview = get_overview_data(self.repo_root)
            return {
                "summary": overview["summary"],
                "assets": overview["assets"],
                "daily_date": overview["daily"]["date_label"],
                "daily_todo": [
                    item["text"] for item in overview["daily"]["items"] if not item["done"]
                ],
            }

        if name == "search_knowledge_base":
            query = str(arguments.get("query", "")).strip()
            hits = search_docs(self.repo_root, query, limit=8)
            return {"query": query, "count": len(hits), "hits": hits}

        if name == "read_markdown_doc":
            rel_path = str(arguments.get("rel_path", "")).strip()
            try:
                doc = read_workspace_doc(self.repo_root, rel_path)
            except (ValueError, PermissionError, FileNotFoundError) as exc:
                return {"error": str(exc)}
            content = doc["content"]
            if len(content) > 3000:
                content = content[:3000] + "\n...（内容已截断）"
            return {"path": doc["path"], "title": doc["title"], "content": content}

        return {"error": f"未知工具: {name}"}

    def chat(self, message: str) -> dict[str, Any]:
        """处理用户输入，返回回答文本、运行模式与完整 Tool Call 轨迹。"""
        cleaned = message.strip()
        if not cleaned:
            return {"reply": "请输入你的问题。", "mode": "local-tools", "tool_calls": []}

        if self.config.llm_enabled:
            return self._chat_with_llm(cleaned)
        return self._chat_local_tools(cleaned)

    def _chat_local_tools(self, message: str) -> dict[str, Any]:
        """离线本地工具路由模式（无需 API Key 即可验证 Tool Calling 数据流）。"""
        lower = message.lower()
        trace: list[dict[str, Any]] = []

        if any(kw in lower for kw in ("进度", "任务", "完成", "overview", "统计", "待办")):
            args: dict[str, Any] = {}
            result = self.execute_tool("get_workspace_overview", args)
            trace.append({"tool": "get_workspace_overview", "arguments": args, "result": result})
            s = result["summary"]
            a = result["assets"]
            todos = result["daily_todo"]
            todo_text = (
                "\n".join(f"  - {t}" for t in todos)
                if todos
                else "  （今日任务已全部完成）"
            )
            rate = s["completion_rate"]
            reply = (
                f"当前仓库总任务完成度：**{s['done']} / {s['total']}（{rate}%）**。\n"
                f"已沉淀知识卡片 **{a['knowledge_cards']}** 篇、"
                f"已就绪 AI 助手 **{a['assistants']}** 个。\n"
                f"今日（{result['daily_date']}）剩余待办：\n{todo_text}"
            )
            return {"reply": reply, "mode": "local-tools", "tool_calls": trace}

        if any(kw in lower for kw in ("目标", "画像", "profile", "背景", "规划", "路线")):
            args = {"rel_path": "00-console/PROFILE.md"}
            result = self.execute_tool("read_markdown_doc", args)
            trace.append({"tool": "read_markdown_doc", "arguments": args, "result": result})
            if "error" in result:
                reply = f"读取个人画像失败：{result['error']}"
            else:
                snippet = "\n".join(result["content"].splitlines()[:18])
                reply = f"已为你读取 `{result['path']}` 的核心内容：\n\n{snippet}"
            return {"reply": reply, "mode": "local-tools", "tool_calls": trace}

        # 默认执行知识库检索
        keyword = message
        for prefix in ("检索", "搜索", "查找", "查一下", "什么是", "关于"):
            keyword = keyword.replace(prefix, " ")
        for suffix in ("的知识卡片", "知识卡片", "的笔记", "笔记", "怎么用", "原理", "？", "?"):
            keyword = keyword.replace(suffix, " ")
        keyword = " ".join(keyword.split()).strip() or message

        args = {"query": keyword}
        result = self.execute_tool("search_knowledge_base", args)
        trace.append({"tool": "search_knowledge_base", "arguments": args, "result": result})

        hits = result["hits"]
        if not hits:
            reply = (
                f"我在知识库中检索了 `{keyword}`，暂未找到直接匹配行。\n"
                "当前运行在 `local-tools` 离线模式，你可以换一个精准关键词（如 `指数退避`、"
                "`FastAPI`、`RAG`），或在 `07-platform/.env` 中配置 `LLM_API_KEY` 启用大模型推理。"
            )
        else:
            lines = [f"- `{h['path']}:{h['line_number']}` — {h['snippet']}" for h in hits[:5]]
            reply = f"共在笔记中检索到 {result['count']} 处匹配 `{keyword}`：\n" + "\n".join(lines)
        return {"reply": reply, "mode": "local-tools", "tool_calls": trace}

    def _chat_with_llm(self, message: str) -> dict[str, Any]:
        """在线 OpenAI 兼容接口 Tool Calling 多轮循环。"""
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": AGENT_SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ]
        trace: list[dict[str, Any]] = []
        url = f"{self.config.llm_base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.llm_api_key}",
            "Content-Type": "application/json",
        }

        with httpx.Client(timeout=30.0, transport=self._transport) as client:
            for _ in range(self.max_steps):
                resp = client.post(
                    url,
                    headers=headers,
                    json={
                        "model": self.config.llm_model,
                        "messages": messages,
                        "tools": TOOLS_SCHEMA,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                assistant_msg = data["choices"][0]["message"]
                messages.append(assistant_msg)

                tool_calls = assistant_msg.get("tool_calls") or []
                if not tool_calls:
                    return {
                        "reply": assistant_msg.get("content") or "",
                        "mode": "llm",
                        "tool_calls": trace,
                    }

                for call in tool_calls:
                    fn = call["function"]
                    name = fn["name"]
                    raw_args = fn.get("arguments") or "{}"
                    try:
                        parsed_args = json.loads(raw_args)
                    except json.JSONDecodeError:
                        parsed_args = {}
                    result = self.execute_tool(name, parsed_args)
                    trace.append({"tool": name, "arguments": parsed_args, "result": result})
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call["id"],
                            "content": json.dumps(result, ensure_ascii=False),
                        }
                    )

        return {
            "reply": "已达到单次最大工具调用轮数（max_steps），请缩小问题范围后重试。",
            "mode": "llm",
            "tool_calls": trace,
        }
