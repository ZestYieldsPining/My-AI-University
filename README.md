# My-AI-University 2.0

> **Personal AI University & AI Agent System**  
> 从个人大学成长管理系统，逐步迭代为真正可运行、可扩展的个人 AI Agent 系统。

## 当前状态

- **当前阶段**：`V1.0` — 个人知识库与大学成长管理系统底座建设
- **启动日期**：2026-11-30
- **核心方向**：AI Agent 应用开发 + 全栈与后端工程能力（目标：大型科技公司）
- **核心技术栈**：Python（当前主线）→ FastAPI / PostgreSQL / RAG / Agent → TypeScript / React / Next.js（后期引入）

## 目录结构（7 大正交模块）

| 目录 | 定位 | V1.0 状态 |
| :--- | :--- | :--- |
| `00-console/` | **总控制台**：长期目标、`PROFILE.md`（共享上下文）、每日任务、每周复盘、架构决策记录（ADR） | ✅ 已启用 |
| `01-learning/` | **学习执行中心**：当前阶段学习路线、每日练习、错题与英语日常打卡 | ✅ 已启用 |
| `02-knowledge/` | **长期知识库**：可复用的技术卡片、计算机基础、AI Agent 原理、论文沉淀 | ✅ 已启用 |
| `03-assistants/` | **AI 助手中心**：6 大专业 AI 助手的 System Prompt 与职责边界 | ✅ P0+P1 已上线（4/6） |
| `04-planning/` | **大学成长规划**：大厂岗位能力差距矩阵、学期目标、竞赛科研与求职 | ✅ V1.0 已上线 |
| `05-projects/` | **作品集文档中心**：4 大核心项目的立项标准、架构与仓库索引（源码独立建仓） | ✅ V1.0 已上线 |
| `06-automation/` | **自动化中心**：Python 自动化脚本、操作日志与权限边界（V3.0 启用） | ⏸️ V3.0 启用 |

## 核心入口

- 每次与 AI 助手开启新对话时，先附带：[00-console/PROFILE.md](./00-console/PROFILE.md)
- 查看 12 个月阶段目标：[00-console/long-term-goals.md](./00-console/long-term-goals.md)
- 查看架构决策记录：[00-console/adr-001-architecture.md](./00-console/adr-001-architecture.md)
- 今日任务清单：[00-console/daily-tasks.md](./00-console/daily-tasks.md)
- 每周复盘记录：[00-console/weekly-review.md](./00-console/weekly-review.md)

## 使用红线

1. **安全第一**：严禁将任何 API Key、Token、密码、个人隐私证件号提交到本仓库。
2. **克制生长**：不要为了“看起来完整”提前新建空子目录，按当前阶段真实需求生长。
3. **版本规范**：重要修改使用清晰的 Git Commit 记录，及时推送至 GitHub Private 仓库备份。
