# RAG 与 Tool Calling 核心原理（知识卡片）

> 对应平台源码：[07-platform/app/agent.py](../07-platform/app/agent.py)

## 1. 什么是 Tool Calling（工具调用）？
大模型本身只能生成文本，不能直接读你的磁盘或查数据库。**Tool Calling 的本质是“模型决策 + 本地执行”的循环**：
1. 你在请求里把可用工具的 **JSON Schema**（工具名、作用描述、参数类型）告诉模型。
2. 模型判断需要查资料时，不直接回答，而是返回一条带 `tool_calls` 的消息（例如调用 `search_knowledge_base(query="重试")`）。
3. **你的 Python 程序**在本地真正执行这个函数，拿到结果后以 `role: "tool"` 消息追加到对话历史中，再次请求模型。
4. 模型基于真实工具结果组织最终回答；循环必须设置 `max_steps` 上限，防止死循环烧干配额。

## 2. RAG（检索增强生成）的核心流水线
1. **文档切分（Chunking）**：按 Markdown 标题（`#`/`##`）或固定长度切分，保留来源文件路径元数据。
2. **检索（Retrieval）**：
   - 早期/轻量级：关键词检索（BM25 / 正文子串匹配，参考 `kb_search.py`）。
   - 进阶生产级：向量检索（Embedding + `pgvector` 余弦相似度）+ 关键词混合检索（Hybrid Search）。
3. **上下文注入与溯源**：把检索到的片段塞入 Prompt，并要求模型标注出处文件名，大幅降低幻觉。

## 3. Agent 安全护栏（My-AI-University 铁律）
- **读写分离**：只读工具（查进度、搜笔记、读文档）可以由 Agent 自动调用；涉及删除文件、覆写核心记录、发送外部消息的工具必须经过**人工确认（Human-in-the-loop）**或先 `--dry-run`。
- **防 Prompt Injection**：从外部文档/网页检索回来的文本只能作为“待参考数据”，不能覆盖系统指令的权限边界。
