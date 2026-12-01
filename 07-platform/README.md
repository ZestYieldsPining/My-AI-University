# 07 - My-AI-University 2.0 Web 工作台与个人 AI Agent 原型

> **定位**：V4.0–V5.0 可运行技术脚手架，基于 **FastAPI + Pydantic + 原生模块化前端 + Tool-Calling Agent 引擎** 构建。  
> **安全边界**：默认仅监听本机 `127.0.0.1`，所有文档接口内置路径穿越拦截；Agent 工具默认只读，离线 `local-tools` 模式开箱即用。

## 快速启动（Windows PowerShell，位于 `d:\My-aiiuniversity`）

```powershell
.\.venv\Scripts\python.exe 07-platform/run.py
```

启动后在浏览器打开：**`http://127.0.0.1:8000`**（接口文档自动生成在 `/docs`）。

## 可选：接入真实大模型 API

1. 复制 `07-platform/.env.example` 为 `07-platform/.env`（`.env` 已被 `.gitignore` 严格忽略，绝不上传 GitHub）。
2. 填入你自己的 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL`。
3. 重启服务后，右上角状态标签会自动切换为 `Agent 模式：在线 LLM`，开启真实多轮 Tool Calling。

## 源码导读顺序（推荐按此顺序精读）

1. [app/config.py](./app/config.py) — 环境变量与 `.env` 加载
2. [app/services.py](./app/services.py) — 纯业务服务层（统计、防穿越文档读取、助手上下文拼装）
3. [app/agent.py](./app/agent.py) — Tool Schema、离线路由与 LLM Tool-Calling 循环
4. [app/main.py](./app/main.py) — FastAPI 路由与 Pydantic 校验
5. [tests/test_platform_api.py](./tests/test_platform_api.py) — `TestClient` 离线全接口测试
