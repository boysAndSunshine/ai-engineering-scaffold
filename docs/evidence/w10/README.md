# W10 验收证据（B V1.0-2：B-F03 向量化入库 + B-F04 语义检索）

- 归档日期：2026-12-21（实际推进 W10）
- 覆盖：B-F03 Embedding + Qdrant 写入、B-F04 问题向量化 + Top-K、入库脚本、检索 API、Qdrant collection
- 结论：**W10 检验点通过** —— Top-5 人工抽查相关率：结果级 117/150 = **78.0%**、问题级命中 29/30 = **96.7%**、Top-1 命中 28/30 = 93.3%（≥70% 达标）
- 提交：B `81e5a22`

## 交付物

| 项 | 位置 | 说明 |
|---|---|---|
| Embedding 客户端（B-F03 / B-F04） | `app/services/embedding.py` | OpenAI 兼容 `/embeddings`（硅基流动 `BAAI/bge-m3`，1024 维）；自动分批（默认 16）、L2 归一化、超时/非 200/结构/维度错误统一 `EmbeddingError` |
| 向量仓储 | `app/repositories/vector_repository.py` | Qdrant `ensure_collection`（Cosine，1024 维，默认集合 `rag_chunks`）/ `upsert` / `query_points` Top-K（可选 `kb_id` 过滤）/ `delete_by_doc` / `count` / `drop_collection` |
| 入库服务 | `app/services/ingestion_service.py` | chunks 表 → 批量 embedding → upsert；point id = `chunk_id`（幂等）；`doc_id`/`kb_id` 过滤、`recreate` 重建；payload 含 `chunk_id / doc_id / kb_id / chunk_index / content / filename / file_type / token_count / page` |
| 入库脚本 | `scripts/ingest.py` | `--doc-id` / `--kb-id` / `--recreate`，输出 JSON 统计 |
| 检索服务 | `app/services/retrieval_service.py` | 问题向量化 → Top-K → 带分数与溯源元数据的结果 |
| 检索 API（B-F04） | `app/api/v1/retrieval.py` | `POST /api/v1/retrieval/search`（`query`、`top_k` 1~20 默认 5、`kb_id` 可选）；502 Embedding 失败 / 503 向量库不可用；统一 ErrorResponse |
| 配置与依赖 | `app/core/config.py`、`requirements.txt` | 新增 `QDRANT_COLLECTION` / `EMBEDDING_DIM` / `EMBEDDING_BATCH_SIZE` / `EMBEDDING_TIMEOUT_SECONDS` / `RETRIEVAL_TOP_K` / `RETRIEVAL_MAX_TOP_K`；`qdrant-client>=1.12`（实测 1.20.1） |
| 演示文档集 | `docs/demo-docs/` | 5 篇制度文档（休假考勤 / 信息安全 / 定价售后 / 差旅报销 / 入职转正），`kb_id=demo-kb`，2443~3031 token/篇 → 24 个切片 |
| 文档同步 | `AGENTS.md`、`README.md`、`docs/architecture.md` | W10 落位约定、接口示例、向量层说明 |

## 检验点核对

| W10 检验点 | 结果 | 证据 |
|---|---|---|
| 入库脚本可跑通 | 通过 | `scripts/ingest.py --recreate` → `{"document_count":5,"chunk_count":24,"indexed_count":24,"collection":"rag_chunks","dim":1024,"recreated":true}`；Qdrant collection `rag_chunks` status=green、points_count=24、size=1024、Cosine |
| 检索 API 可用 | 通过 | `POST /api/v1/retrieval/search` 返回 `query / top_k / result_count / results[chunk_id, doc_id, kb_id, chunk_index, filename, content, score]`；`kb_id=no-such-kb` → 0 条；`kb_id=demo-kb` 过滤生效；`top_k=0` → 422 |
| **Top-5 人工抽查相关率 ≥70%** | **通过** | 30 题 × top_k=5：结果级相关 **117/150 = 78.0%**；问题级命中（Top-5 含目标文档切片）**29/30 = 96.7%**；Top-1 命中 **28/30 = 93.3%**；逐题明细见 `retrieval-eval-30q.log` |
| 回归测试 | 通过 | `pytest -q` **45 passed**（含 MySQL 落库集成 1 项 + Qdrant 集成 1 项；无对应服务时自动 skip），日志 `pytest.log` |
| OpenAPI 对齐 | 通过 | 新增 `retrieval` tag 与 `POST /api/v1/retrieval/search`；B 现 5 paths，快照 `openapi-rag-knowledge-base.json` |

## 人工抽查明细（30 题，kb=demo-kb，top_k=5）

| 指标 | 数值 |
|---|---|
| 题目数 | 30（5 篇文档各 6 题，含 15 道改写问法） |
| Top-1 命中 | 28/30 = 93.3% |
| Top-5 问题级命中（含相关文档切片） | 29/30 = 96.7% |
| Top-5 结果级相关率 | 117/150 = 78.0% |
| 未命中题 | ①「忘记打卡怎么办？」rel 1/5、top1 误中定价文档；②「发票申请后多久能开出来？」rel 0/5、误中差旅报销文档 |

> 两题失手是纯向量单路的典型局限：打卡/发票等短句只占切片一小段，被长切片主题向量稀释；差旅文档中「发票」高频出现形成语义竞争。规划书 W12「B-F09 RRF + rerank」正是针对该问题，W10 不提前做。

## 运行态（2026-12-21 冒烟）

```
MySQL chunks(kb_id='demo-kb')：5 文档 / 24 切片（token 每片 401~800 均在 W9 约束内）
Qdrant collection rag_chunks：green，points_count=24，dim=1024，Cosine
POST /api/v1/retrieval/search  {"query":"年假有几天？","top_k":3,"kb_id":"demo-kb"}
  → 200，3 条命中，top1 员工休假与考勤制度 #0 score 0.616
```

## 已知边界

- **纯向量检索**：只做 embedding + Top-K 余弦召回，不含 BM25/RRF/rerank（规划书 W12 B-F09）；跨主题同词问法有误召回（见上 2 题）
- **页码字段暂空**：W9 chunk 表无逐片页码，payload `page` 预留为 `null`；后续如需页码可扩展解析器与 chunk 表
- **token 数近似估算**：切片 token 为 CJK 1/其他 4 字符近似，非 tiktoken 精确计数
- **演示数据保留**：`kb_id=demo-kb` 的 24 个切片与向量保留在本地 MySQL/Qdrant，供 W11（带引用生成/后台）与 W12（golden QA / RRF+rerank）继续使用；`tests/` 临时数据均已清理
- 本地无 Qdrant / MySQL 的 CI 环境：`tests/test_qdrant_integration.py` 与 `tests/test_chunks_integration.py` 自动 skip，其余 43 项纯单测/接口测试可绿
