# 06 - 自动化中心（Automation）

> **当前状态**：✅ V3.0 本地安全自动化命令行工具已启用，具备 `--dry-run` 试运行、防静默覆盖拦截与审计日志。

## 核心能力与常用命令（Windows PowerShell，位于 `d:\My-aiiuniversity`）

### 1. 检索全仓知识库与笔记（`kb-search`）
```powershell
.\.venv\Scripts\python.exe 06-automation/run.py kb-search "指数退避"
```

### 2. 幂等初始化当日任务模板（`daily-init`）
```powershell
# 先预览，不修改文件
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --dry-run

# 确认写入（若当日区块已存在会自动跳过，保证幂等）
.\.venv\Scripts\python.exe 06-automation/run.py daily-init --log-file logs/automation.log
```

### 3. 自动汇总全仓进度生成每周复盘草稿（`weekly-summary`）
```powershell
# 直接在终端输出草稿
.\.venv\Scripts\python.exe 06-automation/run.py weekly-summary --period 2026-W49

# 安全导出到文件（已存在文件默认拒绝覆盖，需显式传 --force）
.\.venv\Scripts\python.exe 06-automation/run.py weekly-summary --output logs/weekly-draft.md --force
```

## 安全与权限红线
- 自动化默认不静默覆盖已有文件；涉及删除或外部发送的操作必须人工确认。
- 审计日志建议输出到 `logs/`（已被 `.gitignore` 忽略）。
