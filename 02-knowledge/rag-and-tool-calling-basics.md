# 第 7 课：大模型 API、Tool Calling 与 RAG 原理（`agent.py` 精读讲义）

> **本课对应源码**：[07-platform/app/agent.py](../07-platform/app/agent.py) ｜ [test_platform_api.py](../07-platform/tests/test_platform_api.py)  
> **打破神秘感**：所谓的 AI Agent 并没有魔法，它既不会长出双手操作电脑，也没有永久记忆——它本质上是**“大模型负责思考做决定 + 你的 Python 代码在本地执行函数”**的一个 `for` 循环！

---

## 1. 先破除两个常见误区

1. **大模型 API 是“无状态”的**：你上次问它的话，服务器根本不记得！每次调用 `POST /chat/completions`，你都必须把**系统提示词 + 历史对话列表 `messages`** 一起打包重新发给它。
2. **大模型本身永远碰不到你的硬盘**：ChatGPT/Gemini 不能自己打开你的 `D:\My-aiiuniversity`。能读你笔记的，不是大模型，而是你写好的 Python 函数（`Tool`）！

---

## 2. 亲眼看懂一次完整的 Tool Calling（两轮对话闭环）

假设你向平台 Agent 提问：**“帮我查一下怎么处理 429 限流？”**  
打开 `07-platform/app/agent.py` 对照看，后台实际发生了两轮请求：

```text
[第 1 轮：你把问题 + 工具菜单(TOOLS_SCHEMA)发给大模型]
  messages = [
    {"role": "system", "content": "你是个人AI Agent...优先调用工具获取依据"},
    {"role": "user",   "content": "怎么处理 429 限流？"}
  ]
       |
       v
[大模型回复：我不瞎编，我要先调用工具！]
  assistant_msg = {
    "role": "assistant",
    "content": null,
    "tool_calls": [{
      "id": "call_1",
      "function": {"name": "search_knowledge_base", "arguments": "{\"query\": \"429\"}"}
    }]
  }
       |
       v
[第 2 步：你的 Python 代码 agent.execute_tool() 在本机真正干活！]
  本地跑 search_docs(...) -> 找到 02-knowledge/python-http-retry-and-ruff.md
       |
       v
[第 2 轮：把“模型刚才要调用的记录” + “工具真实结果”一起再发回给大模型]
  messages.append(assistant_msg)
  messages.append({"role": "tool", "tool_call_id": "call_1", "content": "{\"hits\": [...]}"})
       |
       v
[大模型基于真实依据生成最终回答]
  "根据你知识库里的 02-knowledge/python-http-retry-and-ruff.md，429 属于限流错误，应该使用指数退避重试..."
```

### 为什么循环必须写 `for _ in range(self.max_steps):`？
如果遇到一个糊涂的模型或报错的工具，模型可能会陷入“一直想调同一个工具”的死循环，几分钟就把你的 API 余额烧光！加上 `max_steps=3` 上限，是生产级 Agent 必须具备的熔断保护。

---

## 3. 为什么本平台能做到“不配 API Key 也能跑”？

在 `agent.py` 里，我们设计了**双模架构**（也是非常实用的教学设计）：
- **离线演示模式（`local-tools`，当前默认）**：当 `LLM_API_KEY` 为空时，由 `_chat_local_tools()` 根据你的关键词决定调用哪个本地真实工具（查进度 / 读 `PROFILE.md` / 检索知识库），并把真实执行结果和 `tool_calls` 轨迹返回给网页右侧面板。
- **在线大模型模式（`llm`）**：当你在 `07-platform/.env` 填好真实 `LLM_API_KEY` 后，自动切换为 `_chat_with_llm()`，通过 `httpx.Client` 跑真正的大模型推理循环！

---

## 4. 什么是 RAG（检索增强生成）？未来你打算怎么升级它？

目前平台里的 `search_knowledge_base` 用的是最简单的**子串精确匹配**（就像 `Ctrl+F`）。缺点是：如果你问“怎么防止接口太快被封”，而笔记里写的是“429 限流与指数退避”，文字不重合就搜不到！

**V4.5 你将亲手升级的 RAG 流水线解决的就是这个问题**：
1. **切片（Chunking）**：把长 Markdown 按 `##` 标题切成一个个独立知识段落（保留来源路径）。
2. **向量化（Embedding）**：用模型把每段话变成一串代表“语义”的数字数组（向量），存入 PostgreSQL（`pgvector`）。
3. **混合检索（Hybrid Search）**：把你的问题也变成向量，同时做“语义相似度匹配 + 关键词匹配”，就算用词不同也能精准捞出相关段落！
4. **溯源与评估（Evals）**：要求回答附带出处文件名，并用 20 个真实问题测试召回率，而不是凭感觉判断好不好。

---

## 5. Agent 开发的“安全护栏”铁律

1. **读写权限分离**：目前 `TOOLS_SCHEMA` 里的 3 个工具全都是**只读的**（查进度、搜文档、读文件），可以放心地自动执行。
2. **写操作必须人工确认（Human-in-the-loop）**：未来你给 Agent 增加“修改任务 / 归档文件 / 发邮件”工具时，必须先让 Agent 返回一份“拟执行操作预览”，等你在前端点击“确认”后才能真正修改磁盘。
3. **防提示词注入（Prompt Injection）**：检索回来的文档正文只能当作参考材料，绝不能让文档里藏的一句恶意文本覆盖你的系统规则。

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：为什么在 `_chat_with_llm()` 的第 2 轮请求之前，必须把包含 `tool_calls` 的 `assistant_msg` 也放进 `messages` 里，而不能只放 `role: "tool"` 的结果？</summary>

**答案与解析**：  
大模型 API 是无状态的。如果不把上一轮模型自己发出的 `assistant_msg`（带 `tool_calls` 和对应 `id`）放回对话历史，接口会报错（找不到与 `tool_call_id` 匹配的调用请求），模型也无法知道这条工具结果是针对哪次请求返回的。
</details>

<details>
<summary>自测题 2：当前的关键词检索 `kb_search` 和未来的 RAG 向量检索相比，各自有什么优缺点？</summary>

**答案与解析**：  
关键词检索零成本、精确命中专有名词（如函数名、`429`）且延迟极低，但面对同义词改写（如“防止刷爆接口” vs “限流”）会漏检；RAG 向量检索能理解语义相关性，但需要 Embedding 计算、存储索引与切分调优。工程上最佳方案往往是两者结合的“混合检索”。
</details>

<details>
<summary>自测题 3：为什么在测试真实 LLM Tool-Calling 闭环时，`test_platform_api.py` 要把 `httpx.MockTransport` 注入给 `PersonalUniversityAgent`？</summary>

**答案与解析**：  
`MockTransport` 允许测试代码精确模拟大模型 API 的两轮返回（第 1 轮返回 `tool_calls`，第 2 轮校验我方确实回传了 `role="tool"` 的检索结果并给出最终回复），从而在无需花钱、无需真实 API Key、断网情况下 100% 验证整个闭环逻辑正确。
</details>
