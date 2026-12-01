# AI Agent 开发学习路线（V3.0 → V5.0 主线）

> **前置条件**：已跑通 `01-learning/python-engineering/` Week 1–4，具备类型注解、`httpx`、日志与 `pytest` 能力。  
> **学习方法**：先精读仓库内已搭好的最小引擎 [07-platform/app/agent.py](../07-platform/app/agent.py)，再逐层扩展能力。

---

## 四阶段实战阶梯

| 阶段 | 核心能力 | 对照阅读 / 实战入口 | 你要亲手攻克的升级任务 |
| :--- | :--- | :--- | :--- |
| **Stage 1：LLM API 与结构化输出** | OpenAI 兼容接口、`messages` 格式、重试与超时、JSON Schema 校验 | [http_toolkit](../01-learning/python-engineering/week04/http_toolkit/client.py) + [agent.py](../07-platform/app/agent.py) | 申请并配置本地 `.env` 中的 `LLM_API_KEY`，让平台 Agent 从 `local-tools` 升级为真实 `llm` 模式 |
| **Stage 2：Tool Calling 闭环** | 工具定义（JSON Schema）、模型返回 `tool_calls`、本地执行并回传结果、`max_steps` 防死循环 | [agent.py](../07-platform/app/agent.py) + [rag-and-tool-calling-basics.md](../02-knowledge/rag-and-tool-calling-basics.md) | 新增 1 个带人工确认的写操作工具（如“向今日任务追加一条待办”） |
| **Stage 3：个人知识库 RAG** | Markdown 切片（按标题 `##` 切分）、Embedding、pgvector / 混合检索、引用溯源 | [kb_search.py](../06-automation/myaiu_auto/kb_search.py) + [portfolio-roadmap.md](../05-projects/portfolio-roadmap.md) | 将关键词检索升级为“关键词 + 向量”混合检索，并给回答加上出处文件路径 |
| **Stage 4：评估、流式与多 Agent** | 离线评估集（Recall / 准确率）、SSE 流式输出、多助手路由协作、安全护栏 | [03-assistants/](../03-assistants/README.md) | 建一份 20 个真实问题的评估集，量化对比检索与 Prompt 改动前后的命中率 |
