# W1 终检复验记录（2026-12-20 · W1D5）

> 目的：W1 检验点第二轮回检 + C-F01 分层一致性审计（对应 W1D5 任务）。

## 1. C-F01 分层一致性审计

- 范围：A（`ai-assistant/backend/app`）、B（`rag-knowledge-base/app`）、模板（`templates/backend-fastapi/app`）
- 结构：三处七层目录（`api / core / db / models / repositories / schemas / services`）齐全，与 `docs/standards/architecture.md` 一致
- **发现偏差**：A 的 `api/` 层（`auth.py` / `sessions.py` / `deps.py`）直接 import `repositories`，违反「api 不得直接调 repositories」
- **修复**：
  - 新增 `services/auth_service.py`（注册 / 登录 / 游客会话认领 / 按 id 查用户）
  - 新增 `services/session_service.py`（分页列表 / 新建 / 重命名 / 软删除 / 历史消息）
  - `api/v1/auth.py`、`api/v1/sessions.py`、`api/deps.py` 改为只调 service；业务异常（`UsernameTakenError` / `InvalidCredentialsError` / `SessionNotFoundError`）在 api 层映射为 HTTP 状态码
- 复验：`grep -rn "repositories" app/api` 无命中；A 仓库 pytest 33 passed；A 提交 `5099ff9`

## 2. C-F03 OpenAPI 防漂移复验

对比 `app.openapi()` 与最新归档快照（`docs/evidence/w5/`）：

- A：与 `w5/openapi-ai-assistant.json` 完全一致（10 条路径）
- B：与 `w5/openapi-rag-knowledge-base.json` 完全一致（2 条路径）

分层重构未改变 API 形状；`docs/evidence/w1/openapi-*.json` 作为 W1 时点存档保留，不覆盖。

## 3. C-F02 Git 规范与 AGENTS.md 复验

- 三仓库 `core.hooksPath = .githooks`；全量 commit 0 违规（A 21 / B 6 / C 10，含本次提交）
- AGENTS.md 测试命令实测：
  - A：`cd backend && ../../../.venv/bin/python -m pytest` → 33 passed
  - B：`../../.venv/bin/python -m pytest` → 2 passed（本次补 `tests/test_health.py`；原 tests/ 只有 `__init__.py`，命令空跑）
  - C：`cd templates/backend-fastapi && ../../../../.venv/bin/python -m pytest` → 2 passed（**本次修正** `../../../.venv` 少一层，改为 `../../../../.venv`；模板 README 同步修正并补 `tests/test_health.py`）

## 4. 周检验点复核

| 检验点 | 结果 | 证据 |
|---|---|---|
| 三服务 healthcheck=healthy | 通过 | `aijob-mysql` / `aijob-redis` / `aijob-qdrant` 均 `Up (healthy)` |
| git log 全 conventional | 通过 | 三仓库全量 commit 0 条违规；钩子 `.githooks` 生效 |
| /docs 可开 | 通过 | TestClient：`/health` 200、`/docs` 200、未知路径 404 统一 `{"code":404,...}`、`/api/v1/auth/me` 无 token 401、`/api/v1/sessions` 200 |
