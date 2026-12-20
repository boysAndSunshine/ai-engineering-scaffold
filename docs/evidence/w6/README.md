# W6 验收证据（A V1.1-2 · A-F08 上传+抽文本 / A-F09 Web 管理后台三页）

- 归档日期：2026-12-20
- 覆盖：A-F08 文件上传与解析（选择/拖拽、进度、服务端抽文本参与对话）；A-F09 Web 管理后台（会话 / 用户 / 模型配置三页，列表强制分页）
- 结论：两项功能开发与验证均通过；上传后追问引用文档回答正确，后台三页浏览器回归通过

## 交付物与提交

| 项 | 位置 | 提交 |
|---|---|---|
| 上传与抽取服务 | `repos/ai-assistant/backend/app/services/file_service.py`（txt/md/pdf/docx 抽取、类型/大小/空文件校验、落盘 `data/uploads`） | A `f3247fc` |
| 文件接口 | `backend/app/api/v1/files.py`（`POST /api/v1/files` 201 / `GET /files` 强制分页 / `GET /files/{id}`） | A `f3247fc` |
| 文件数据层 | `backend/app/models/file.py`、`repositories/file_repository.py`（`files` 表，归属同会话规则） | A `f3247fc` |
| 对话注入 | `chat_service.prepare_chat` 读 `file_ids` → `build_system_prompt` 注入附件文本（`FILE_CONTEXT_TOKEN_BUDGET=3200` token）；`ChatRequest.file_ids`（最多 5） | A `f3247fc` |
| 后台接口 | `backend/app/api/v1/admin.py`、`services/admin_service.py`、`models/model_config.py`、`schemas/admin.py`（会话/用户分页 + 模型配置 GET/PUT；`X-Admin-Token` 门禁） | A `f3247fc` |
| 管理后台前端 | `repos/ai-assistant/admin/`（Vue3 + Vite + TS + Element Plus；`views/SessionsView|UsersView|ModelConfigView.vue`；dev 5174） | A `048fe3d` |
| H5 上传 UI | `frontend/src/platform/upload.ts`（H5 XHR 进度 / 小程序 `uni.uploadFile`）、`api/files.ts`、`pages/index/index.vue`（附件按钮 + H5 原生拖拽 + 已上传 chip + 发送携带 `file_ids`） | A `1f3ba92` |
| 测试与配置 | `backend/tests/test_file_service.py`、`test_admin_schema.py`、`test_config_guard.py`（新增 ADMIN_TOKEN 守卫）；`core/config.py`（上传/ADMIN_TOKEN/CORS 5174）、`requirements.txt`、`.env.example`、`README.md`、`AGENTS.md` | A `f3247fc` / `1f3ba92` |

## 验收核对

| 项 | 结果 | 证据 |
|---|---|---|
| W6 检验点①：上传后追问答对 | 通过 | 上传 `/tmp/w6_smoke.txt`（星河计划：代号 ZY-7781 / 负责人 林远 / 上线 2026-03-15）→ `POST /api/v1/chat` 带 `file_ids:[1]` 问「代号是什么？负责人是谁？」→ 回答「根据文档：项目代号：**ZY-7781**；负责人：**林远**」；同会话追问「目标上线日期？」→「2026-03-15」 |
| W6 检验点②：列表强制分页 | 通过 | `GET /api/v1/admin/sessions?page=1&page_size=3` → total=3、items=3；`page_size=51` → 422；`GET /api/v1/files?page_size=51` → 422；`page=1&page_size=10` → 200 |
| 上传错误分支 | 通过 | `.exe` → 415「仅支持 .txt / .md / .pdf / .docx 文件」；空文件 → 422「文件内容为空」；11MB → 413「文件超过 10MB 限制」；对话引用不存在文件 → 404「文件不存在或无权访问」 |
| 文本抽取 | 通过 | pytest：txt（UTF-8 / GB18030）、docx（段落 + 表格）、PDF（pypdf 文本）、非法 PDF → FileExtractionError、不支持扩展名 → UnsupportedFileTypeError；`build_system_prompt` 注入文档名与文本并受 token 预算截断 |
| 后端单元测试 | 通过 | pytest **48 passed**（原 34 + `test_file_service.py` 10 + `test_admin_schema.py` 4） |
| 后台接口（curl 冒烟） | 通过 | 无 token `/admin/sessions` → 401；带 `X-Admin-Token`：sessions 200（含 message_count / 归属用户）、users 200（session_count / message_count）、model-config GET `source=env` → PUT `source=db`（temperature 0.3/max_tokens 768 生效回读）→ 改回 0.7/1024；`/admin/sessions/{id}/messages` 4 条消息；DELETE 204、再次 DELETE 404；`include_deleted=true` 显示 `deleted: true` |
| H5 浏览器回归（选择上传 + 问答） | 通过 | Playwright（Chromium headless）：点「附件」→ 选 `w6_ui_doc.txt` → chip「w6_ui_doc.txt」+ toast「已解析…」→ 发送「云端笔记项目的代号和负责人是什么？」→ 回答「代号是 NE-2026，负责人是周岚」；截图 `screenshots/h5-upload-attached.jpg`、`h5-upload-qa.jpg` |
| H5 浏览器回归（拖拽上传） | 通过 | 原生 DOM `drop` 注入 `拖拽文档.md` → chip 出现 + toast「已解析「拖拽文档.md」18 字」；截图 `h5-drag-upload.jpg`（注：uni-app 包装事件会丢 `dataTransfer`，改为 H5 onMounted 直接监听原生 drop） |
| 管理后台浏览器回归 | 通过 | Playwright：会话管理（3 行：w6_demo #8 / 游客；Total 3；分页 20/page）、查看消息抽屉（user/assistant 2 条）、用户管理（w6_demo / 2 会话 / 2 消息）、模型配置（后台已保存 / API Key 已配置 / base_url 只读 / 保存 toast「模型配置已保存」）；截图 4 张 |
| 前端构建检查 | 通过 | `npm run lint` / `type-check` / `format:check` 通过；`build:h5`、`build:mp-weixin` 通过；`admin npm run build`（vue-tsc + vite）通过 |
| 前端页面零报错 | 通过 | Playwright `pageerror` 捕获为空 |
| 架构约束 | 通过 | 后台/文件接口均走 `api → services → repositories`；api 层无 repositories import |

## 归档文件

- `openapi-ai-assistant.json` — A 当前 OpenAPI **17 paths**（新增 `/api/v1/files`、`/api/v1/files/{file_id}`、`/api/v1/admin/sessions`、`/api/v1/admin/sessions/{session_id}`、`/api/v1/admin/sessions/{session_id}/messages`、`/api/v1/admin/users`、`/api/v1/admin/model-config`，tags 新增 files / admin）
- `openapi-rag-knowledge-base.json` — B 当前 OpenAPI（2 paths，未变）
- `screenshots/h5-upload-attached.jpg` — H5 选择文档上传成功（chip + 附件按钮）
- `screenshots/h5-upload-qa.jpg` — 上传后问答复用文档内容（NE-2026 / 周岚）
- `screenshots/h5-drag-upload.jpg` — H5 拖拽上传（拖拽文档.md chip）
- `screenshots/admin-sessions.jpg` — 后台会话管理（强制分页表）
- `screenshots/admin-session-messages.jpg` — 后台查看会话消息抽屉
- `screenshots/admin-users.jpg` — 后台用户管理
- `screenshots/admin-model-config.jpg` — 后台模型配置

## 已知边界

- 小程序 / APP 端上传走 `uni.chooseMessageFile` / `uni.chooseFile` + `uni.uploadFile`，未做真机/模拟器运行时验证（构建通过）
- 模型配置页可改 `model / temperature / max_tokens`；`base_url` 与 `DEEPSEEK_API_KEY` 仍从环境变量读取（不落库、不回显明文）；不做运行时多模型切换
- 后台鉴权为共享口令 `X-Admin-Token`（规划「后台不做统计/权限」）；生产环境默认口令会拒绝启动
- 扫描版 PDF 无 OCR，抽取文本为空时返回 422

## 复核命令（在 workspace 根执行）

```bash
# 后端测试（48 项）
cd repos/ai-assistant/backend && ../../../.venv/bin/python -m pytest -q

# 上传 + 带 file_ids 对话
curl -F "file=@/tmp/w6_smoke.txt" http://127.0.0.1:8000/api/v1/files
curl -N -X POST http://127.0.0.1:8000/api/v1/chat -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"代号是什么？"}],"file_ids":[1]}'

# 管理后台接口
curl -H "X-Admin-Token: dev-admin-token-change-me" "http://127.0.0.1:8000/api/v1/admin/sessions?page=1&page_size=20"
curl -H "X-Admin-Token: dev-admin-token-change-me" "http://127.0.0.1:8000/api/v1/admin/users?page=1&page_size=20"
curl -H "X-Admin-Token: dev-admin-token-change-me" http://127.0.0.1:8000/api/v1/admin/model-config

# 前端 / 管理后台构建
cd ../frontend && npm run lint && npm run type-check && npm run build:h5
cd ../admin && npm run build
```
