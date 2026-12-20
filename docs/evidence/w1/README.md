# W1 验收证据（基建启动）

- 归档日期：2026-12-19（W1D4）；复验日期：2026-12-20（W1D5）
- 覆盖：C-F01 ~ C-F04、AGENTS.md、Python + FastAPI 最小闭环
- 结论：W1 三条检验点全部通过

## 检验点核对

| 检验点 | 结果 | 证据 |
|---|---|---|
| 三服务 healthcheck=healthy | 通过 | `docker compose down && up -d` 后 8s 内 `aijob-mysql` / `aijob-redis` / `aijob-qdrant` 全为 healthy；库 `ai_assistant`（sessions / messages 表）、`rag_kb` 仍在；Redis `PONG`；Qdrant `/readyz` 200 |
| git log 全 conventional | 通过 | 三仓库共 22 条 commit（A 13 / B 4 / C 5）0 条违规；三仓库 commit-msg 钩子对非规范消息均拦截（exit=1） |
| /docs 可开 | 通过 | A(:8000)、B(:8001) 的 `/health`、`/api/v1/health`、`/docs`、`/redoc`、`/openapi.json` 均 200；未知路径 404 统一 `{"code":404,"message":"Not Found","detail":null}` |

## 归档文件

- `openapi-ai-assistant.json` — A 仓库 OpenAPI（`AI Assistant API` v1.0.0，6 条路径）← W1 时点存档
- `openapi-rag-knowledge-base.json` — B 仓库 OpenAPI（`RAG Knowledge Base API` v1.0.0，2 条路径）← W1 时点存档
- `verification-2026-12-20.md` — W1D5 终检复验记录：C-F01 分层审计（api 层直调 repositories 已收敛到 service）、C-F02 命令实测、C-F03 OpenAPI 与 w5 快照零漂移

## 复核命令（在 workspace 根执行）

```bash
# 1) Compose 三服务
cd repos/ai-engineering-scaffold/docker
docker compose up -d
docker inspect --format '{{.Name}} {{.State.Health.Status}}' aijob-mysql aijob-redis aijob-qdrant
docker exec aijob-mysql mysql -uroot -proot -N -e "SHOW DATABASES;" | grep -E 'ai_assistant|rag_kb'

# 2) Git 钩子：非规范消息应被拒绝（期望 exit=1）
cd repos/ai-assistant && git commit --allow-empty -m "bad message"

# 3) A/B Swagger 与统一错误响应
cd repos/ai-assistant/backend && ../../../.venv/bin/uvicorn app.main:app --port 8000
# 另开终端：cd repos/rag-knowledge-base && ../../.venv/bin/uvicorn app.main:app --port 8001
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/docs
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8001/openapi.json
curl -s http://127.0.0.1:8000/api/v1/not-exist-xyz   # 期望 {"code":404,...}
```
