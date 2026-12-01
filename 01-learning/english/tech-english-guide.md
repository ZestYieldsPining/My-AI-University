# 技术英语高频速查手册（CS & AI Agent 方向）

> **使用方式**：写 Git Commit、提 GitHub Issue/PR、读英文文档或与英语教练练口语时随时翻阅。

---

## 一、Git Commit 常用动词前缀（Conventional Commits）

| 前缀 | 适用场景 | 示例 |
| :--- | :--- | :--- |
| `feat:` | 新增功能 | `feat(agent): add knowledge base search tool` |
| `fix:` | 修复 Bug | `fix(cli): prevent overwriting existing report without --force` |
| `docs:` | 仅修改文档 | `docs(readme): update local startup instructions` |
| `refactor:` | 重构（不改变外部行为） | `refactor(parser): extract line matching helper` |
| `test:` | 补充或修改测试 | `test(platform): cover path traversal rejection` |
| `chore:` | 构建/依赖/工具配置 | `chore: pin fastapi and uvicorn in requirements-dev.txt` |

---

## 二、GitHub Issue / PR 常用地道句型

- **说明复现步骤**：`Steps to reproduce:` / `Expected behavior:` / `Actual behavior:`
- **礼貌请教与沟通**：
  - `Could you clarify whether ... is intentional?`（能确认一下……是否是预期设计吗？）
  - `I ran into an edge case when ...`（我在……时遇到了一个边界情况）
  - `Good catch! I've updated ... to handle that.`（抓得好！我已经更新了……来处理这个问题）
  - `Let's keep this minimal for now and iterate later.`（我们先保持最小实现，后续再迭代）

---

## 三、40 个高频工程与 AI Agent 核心词汇

### 工程与后端（20 词）
1. `dependency injection` 依赖注入
2. `idempotent` 幂等的（多次执行结果一致）
3. `immutable` 不可变的
4. `serialization` 序列化（如对象转 JSON）
5. `deserialization` 反序列化
6. `validation` 参数/数据校验
7. `middleware` 中间件
8. `endpoint` 接口端点
9. `payload` 请求体或响应体的核心数据载荷
10. `schema` 数据模式 / 结构定义
11. `rate limit` 限流
12. `exponential backoff` 指数退避
13. `timeout` 超时
14. `concurrency` 并发
15. `latency` 延迟
16. `throughput` 吞吐量
17. `path traversal` 路径穿越（安全漏洞）
18. `environment variable` 环境变量
19. `containerize` 容器化
20. `regression test` 回归测试

### AI Agent 与大模型（20 词）
21. `context window` 上下文窗口
22. `system prompt` 系统提示词
23. `structured output` 结构化输出
24. `tool calling` 工具调用（Function Calling）
25. `grounding` 基于真实依据生成（防幻觉）
26. `hallucination` 模型幻觉
27. `retrieval` 检索
28. `chunking` 文档分块
29. `embedding` 向量嵌入
30. `cosine similarity` 余弦相似度
31. `rerank` 重排序
32. `hybrid search` 混合检索（关键词 + 向量）
33. `orchestration` 编排调度
34. `human-in-the-loop` 人工介入确认（HITL）
35. `guardrail` 安全护栏
36. `prompt injection` 提示词注入攻击
37. `streaming response` 流式响应（如 SSE）
38. `evaluation / evals` 模型与 Agent 评估
39. `trace` 执行链路追踪
40. `fallback` 降级兜底策略
