# W9 验收证据（B V1.0-1：B-F01 解析清洗 + B-F02 语义切片）

- 归档日期：2026-12-21（日历 W1D6 / 实际推进 W9）
- 覆盖：B-F01 四种文档解析+清洗、B-F02 语义边界切片、chunk 表与接口
- 结论：**W9 两项检验点通过** —— 重复解析切片数稳定（6=6）、每片 400~800 token（长文档 6 片：777/779/779/779/779/649）
- 提交：B `da6bae1`

## 交付物

| 项 | 位置 | 说明 |
|---|---|---|
| 文档解析与清洗（B-F01） | `app/services/parser.py` | PDF（pypdf）/ Word（python-docx，段落+表格）/ TXT / MD；扩展名白名单、空文件、10MB 上限校验；清洗幂等 |
| 语义边界切片（B-F02） | `app/services/chunker.py` | 段落/句子边界优先；400~800 token；相邻片 overlap ≈80 token；纯函数确定性输出 |
| 编排服务 | `app/services/document_service.py` | 解析 → 清洗 → 切片 → 落库 |
| chunk 表 | `app/models/chunk.py`、`app/db/session.py`、`app/repositories/chunk_repository.py` | `(doc_id, chunk_index)` 唯一，`kb_id` 可空，LONGTEXT 正文；同 doc_id 重建幂等 |
| 接口 | `app/api/v1/documents.py` | `POST /api/v1/documents/parse`（上传解析，201）、`GET /api/v1/documents/{doc_id}/chunks`；统一 ErrorResponse |
| 规范补齐 | `requirements.txt`、`AGENTS.md`、`README.md`、`docs/architecture.md`、`app/core/config.py` | 补 sqlalchemy/aiomysql/multipart/pypdf/python-docx；W9 落位约定；切片参数配置化 |

## 检验点核对

| W9 检验点 | 结果 | 证据 |
|---|---|---|
| 重复解析切片数稳定 | 通过 | `handbook.txt` 连续两次上传均 `chunk_count=6`、tokens `[777,779,779,779,779,649]`；`tests/test_chunker.py::test_chunking_is_deterministic_for_repeated_parse`、`test_parse_and_chunk_stable_across_repeats` |
| 每片 400~800 token | 通过 | 长文档 6 片 token 均在 400~800；遍历 15~140 句 126 组样本 0 越界（多片场景）；超长单句按预算硬切 3 片 720/800/640；单行短文档（<400t）保留单片 |
| 四种格式解析 | 通过 | 冒烟上传 .txt/.md/.docx/.pdf 均 201：txt 6 片、md 3 片（786/563/433）、docx 1 片、pdf 1 片 |
| chunk 表落库与查询 | 通过 | 冒烟 5 个 doc_id 共 17 行入库；`GET .../chunks` 与上传响应切片逐字一致；清理后 `chunks` 0 行 |
| OpenAPI 对齐 | 通过 | 新增 `documents` tag 与 2 个 path；B 当前 4 paths（`/health`、`/api/v1/health`、`/api/v1/documents/parse`、`/api/v1/documents/{doc_id}/chunks`），快照 `openapi-rag-knowledge-base.json` |
| 回归测试 | 通过 | `pytest -q` 27 passed（含 MySQL 集成测试 1 项；无 MySQL 环境自动 skip），日志 `pytest.log` |

## 冒烟记录（2026-12-21，8001 端口，已清理测试数据）

```
handbook.txt  → 201 doc_id=10e50c2b... text_length=4692 total_tokens=4323 chunk_count=6 [777,779,779,779,779,649]
notes.md      → 201 doc_id=5f4a1719... text_length=1888 total_tokens=1738 chunk_count=3 [786,563,433]
plan.docx     → 201 doc_id=2d8d6cfe... chunk_count=1 [18]
hello.pdf     → 201 doc_id=4f66f2a8... chunk_count=1 [3]
GET /api/v1/documents/{doc_id}/chunks → 200，与上传响应一致
/docs → 200，/openapi.json → 200
```

## 已知边界

- token 数为近似估算（CJK 1 token、其他 4 字符 1 token），非 tiktoken 精确计数；W10 换真实 embedding 前可保持此口径
- 极端等长句子场景下（无法在句子边界让两侧都 ≥400）会按字符级回挪最小片段补齐尾片，允许断句；常规长文档不触发
- 文档原文未落盘（仅 chunks 表存切片正文）；W10 如有需要可补 documents 表/原文存储
- `chunks.kb_id` 目前仅记录不校验归属（W12 B-F11 归属校验接入）
