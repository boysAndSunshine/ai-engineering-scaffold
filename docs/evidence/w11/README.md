# W11 验收证据（B V1.0-3：B-F05 带引用回答 + B-F07 知识库后台）

- 归档日期：2026-12-24（实际推进 W11）
- 覆盖：B-F05 Prompt + 引用角标 `[1][2]` + 无依据兜底拒答；B-F07 知识库管理后台 CRUD / 重建索引 / 状态展示
- 结论：**W11 检验点通过** —— 域内问答实测带 `[1][2]` 且引用与来源一一对应；3 道域外问题全部触发拒答、不编造；重建索引连续两次 `24 → 24`、全量 `recreate` 连续两次 `19 → 19`（幂等）

## 交付物

| 项 | 位置 | 说明 |
|---|---|---|
| 大模型客户端（B-F05） | `app/services/llm_client.py` | OpenAI 兼容 `/chat/completions`（DeepSeek `deepseek-flash`），超时/非 200/结构异常统一 `LLMError` |
| 带引用回答服务 | `app/services/rag_service.py` | 检索 Top-K → `RAG_MIN_SCORE`（0.50）门禁 → 带编号 Prompt → `[1][2]` 角标归一化；无有效命中直接返回固定拒答文案、不调用大模型；漏标时补挂 `[1]` 并标记 `citation_repaired` |
| 问答 API | `app/api/v1/rag.py` | `POST /api/v1/rag/answer`，返回 `answer / citations / refused / hit_count / top_score / citation_repaired / model`；502 Embedding/LLM 失败、503 向量库不可用 |
| 文档汇总仓储 | `app/repositories/document_repository.py` | 按 `doc_id` 聚合 `chunks` 表，不建冗余文档表 |
| 向量仓储增强 | `app/repositories/vector_repository.py` | 新增 `delete_by_kb`；`count()` 在集合不存在时返回 0 |
| 知识库服务 | `app/services/kb_service.py` | 列表/详情/删除（先删向量再删 chunks）/按范围重建索引（不误删其他库）/状态汇总 |
| 知识库 API | `app/api/v1/knowledge_base.py` | `GET /api/v1/kb/documents`、`GET\|DELETE /api/v1/kb/documents/{doc_id}`、`POST /api/v1/kb/reindex`、`GET /api/v1/kb/status` |
| Web 管理后台 | `web/` | Vue3 + Vite；状态卡、文档上传/列表/删除、重建索引、带引用问答（角标可点击跳转引用卡片）；构建产物 `web/dist` 由 FastAPI 同源托管 `SERVE_WEB=true` |
| 模型兼容 | `app/models/chunk.py` | 主键 `BigInteger().with_variant(Integer(), "sqlite")`，MySQL 保持 BIGINT，本地无 Docker 时可用 SQLite 验证 |
| 配置与文档 | `app/core/config.py`、`AGENTS.md`、`README.md` | 新增 `LLM_TIMEOUT_SECONDS` / `RAG_MIN_SCORE` / `RAG_REFUSAL_TEXT` / `SERVE_WEB` / `WEB_DIST_DIR`；W11 落位约定与接口示例 |

## 检验点核对

| W11 检验点 | 结果 | 证据 |
|---|---|---|
| 带 `[1][2]` | 通过 | 3 道域内问题均返回带角标回答，如「出差住宿标准是多少？」→「一线城市：每晚不超过六百元 [1]；境外住宿：每晚不超过一百五十美元或等值当地货币 [2]」；`citations` 含对应 `filename / chunk_id / content / score` |
| 无命中不编造 | 通过 | 「如何发射火箭？」「量子计算的原理是什么？」「明天股票会涨吗？」top_score 分别 0.378 / 0.373 / 0.412，全部低于 0.50 → `refused=true`、`citations=[]`、固定文案「根据现有知识库资料，无法回答该问题。」，未调用大模型 |
| 重建索引幂等 | 通过 | 连续两次 `POST /kb/reindex {"kb_id":"demo-kb"}` → `indexed_count` 均 24、Qdrant `vector_count=24`；全量 `{"recreate":true}` 连续两次 → 均 19（删除 1 篇后）；`point id = chunk_id` |
| 后台 CRUD | 通过 | 5 篇文档列表 + 详情；删除 1 篇 → `deleted_chunks=5`、向量 `24 → 19`、文档 `5 → 4`；随后补回演示文档并恢复 `5 文档 / 24 切片 / 24 向量` |
| 同源托管 Web | 通过 | `GET /` → 200，页面标题与 Vue 构建产物正常加载 |
| 回归测试 | 通过 | `pytest -q` **70 passed, 1 skipped**（新增 24 项 B-F05/B-F07 单测与接口测试），日志 `pytest.log` |
| OpenAPI 对齐 | 通过 | 新增 `rag` / `knowledge-base` tag，共 10 paths，快照 `openapi-rag-knowledge-base.json` |

## 运行态说明（2026-12-24）

- 本机 Docker Desktop 从命令行拉起时 Dashboard/Electron 连接失败， daemon 自动停止；为不阻塞 W11 验收，采用**原生 Qdrant 1.20.4 二进制（6333）+ SQLite（aiosqlite）** 完成真实端到端验证，Embedding（硅基流动 `BAAI/bge-m3` 1024 维）与生成模型（DeepSeek `deepseek-flash`）均为真实调用，非 mock
- 生产 Compose 仍为 MySQL 8.0 + Qdrant；SQLite 仅用于本地无 Docker 时的验证降级，不影响 MySQL 路径
- 完整逐项实测输出见 `w11-e2e.log`

## 已知边界

- B-F05 相关性门禁为固定阈值 `RAG_MIN_SCORE=0.50`（按 W10 30 题分数分布 0.50~0.71 与域外 0.37~0.41 设定），未做动态阈值或 rerank（属 W12 B-F09）
- 引用角标为服务端归一化，不校验模型论述与切片逐句事实一致性；后续 W12 golden QA 覆盖引用准确率
- `web/dist` 被 `.gitignore` 忽略，部署前需 `cd web && npm install && npm run build`
