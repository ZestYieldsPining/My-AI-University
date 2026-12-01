# 全栈与后端工程学习路线（Python FastAPI → TypeScript / React / Next.js）

> **节奏铁律**：Month 4–9 先打穿 Python 后端 + PostgreSQL + Redis + Docker；Month 10–12 再正式引入第二语言 TypeScript + React + Next.js。

---

## 一、阶段一：Python 后端与数据层（Month 4–9）

1. **FastAPI 核心（当前平台已搭好样板，可直接精读）**
   - 路由与 Pydantic 请求/响应模型：[07-platform/app/main.py](../07-platform/app/main.py)
   - 业务逻辑分层与路径安全校验：[07-platform/app/services.py](../07-platform/app/services.py)
   - 离线接口测试（`TestClient`）：[07-platform/tests/test_platform_api.py](../07-platform/tests/test_platform_api.py)
2. **数据库与缓存**
   - `PostgreSQL`：表结构设计、外键与索引、SQL 查询优化、SQLAlchemy / psycopg + `pgvector` 扩展。
   - `Redis`：会话状态缓存、接口限流计数（Rate Limiting）、异步任务队列基础。
3. **工程与部署**
   - `asyncio` 异步并发、SSE（Server-Sent Events）流式对话响应。
   - `Linux` 常用命令、`Dockerfile` 多阶段构建与 `docker-compose.yml` 编排（FastAPI + PostgreSQL + Redis）。

## 二、阶段二：现代前端全栈（Month 10–12）

1. **TypeScript**：类型系统、接口与泛型（对照 Python `typing` 快速上手）。
2. **React**：组件化拆分、状态管理（`useState`/`useEffect`）、自定义 Hook。
3. **Next.js**：App Router 路由、服务端/客户端组件边界、对接 FastAPI SSE 流式输出。
4. **最终合龙**：用 Next.js 重写并升级 `07-platform` 的原生 HTML/JS 界面，完成独立软件作品集 **My-AI-University App**。
