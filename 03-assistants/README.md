# 03 - AI 助手中心（Assistants）

存放 6 大专业 AI 助手的 System Prompt、职责边界与协作模板。  
所有助手共用根目录下的共享上下文文件：[../00-console/PROFILE.md](../00-console/PROFILE.md)。

## 6 大助手规划（分批上线）

| 助手 | 定位 | 建设优先级 | Prompt 文件 |
| :--- | :--- | :--- | :--- |
| 1. 编程学习导师 | Python 工程化、数据结构与算法、代码审查与排错 | **P0（已就绪 ✅）** | [01-coding-mentor.md](./01-coding-mentor.md) |
| 2. 英语与成长教练 | 词汇/听力/口语/技术英语、时间管理与每周复盘 | **P0（已就绪 ✅）** | [02-english-growth-coach.md](./02-english-growth-coach.md) |
| 3. 大学规划顾问 | 学期规划、竞赛、科研、实习与大厂求职 | **P1（已就绪 ✅）** | [03-university-planning-advisor.md](./03-university-planning-advisor.md) |
| 4. 科研与自动化助手 | 论文阅读辅助、资料整理、报告生成与安全自动化设计 | **P1（已就绪 ✅）** | [04-research-automation-assistant.md](./04-research-automation-assistant.md) |
| 5. AI Agent 开发教练 | LLM API、Prompt、Tool Calling、RAG、Agent Workflow | **P2（已就绪 ✅）** | [05-ai-agent-coach.md](./05-ai-agent-coach.md) |
| 6. 全栈与后端教练 | FastAPI、PostgreSQL、Redis、TypeScript、React、Next.js | **P2（已就绪 ✅）** | [06-fullstack-backend-coach.md](./06-fullstack-backend-coach.md) |

## 标准使用流程（V1.0–V2.0）

1. 在 Gemini Pro（新建 Gem）或 ChatGPT（新建 Project / 对话）中填入对应助手的 System Prompt。
2. 每次开新对话或每周更新状态后，粘贴 [../00-console/PROFILE.md](../00-console/PROFILE.md) 作为共享上下文。
3. 产出有价值的总结或笔记后，用 Typora 整理入库并 `git push` 同步到 GitHub。
