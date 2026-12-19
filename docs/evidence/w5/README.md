# W5 验收证据（A V1.1-1 · A-F07 / A-F11 / C-F09）

- 归档日期：2026-12-20（W5 收尾）
- 覆盖：A-F07 流式 Markdown + 代码高亮；A-F11 先体验后登录 + JWT；C-F09 多环境配置与密钥管理雏形
- 结论：三项功能开发与验证均通过；W4 遗留的小程序运行时问答待人工扫码登录微信开发者工具后补录

## 交付物与提交

| 项 | 位置 | 提交 |
|---|---|---|
| A-F07 解析与高亮 | `repos/ai-assistant/frontend/src/utils/markdown.ts` | A `fb01fca` |
| A-F07 渲染组件 | `frontend/src/components/MarkdownView.vue`、`MarkdownInline.vue`；对话页接入 | A `fb01fca` / `0dbeeaa` |
| A-F11 后端鉴权 | `backend/app/api/v1/auth.py`、`api/deps.py`、`core/security.py`、`models/user.py`、`repositories/user_repository.py`、`schemas/auth.py` | A `0ae9776` |
| A-F11 会话归属 | `sessions.user_id` + `SessionRepository.get_for_owner / claim_sessions`；`/chat`、`/sessions` 可选鉴权 | A `0ae9776` |
| A-F11 前端登录 | `frontend/src/api/auth.ts`、`platform/auth.ts`、`platform/storage.ts`、传输层自动 Authorization、登录/注册弹层、游客会话认领 | A `13d9d53` |
| C-F09 规范与模板 | `docs/standards/environment-config.md`、`templates/env/{README,.env.development.example,.env.production.example}`、`templates/backend-fastapi/app/core/config.py` | C 本提交 |
| C-F09 A/B 落地 | `backend/app/core/config.py` / `app/core/config.py` 的 APP_ENV 级联 + production 守卫；`.env.example`、`.env.production.example`、`.gitignore` | A `529f1aa` / B `b960f67` |

## 验收核对

| 项 | 结果 | 证据 |
|---|---|---|
| A-F07 Markdown 解析 | 通过 | Node 单测：标题/段落/列表/引用/hr/围栏代码 + 行内 code/bold/italic/strike/link；任意流式截断前缀不抛错（未闭合围栏/加粗按普通文本）；js/ts、py、sh、sql 高亮 token 正确 |
| A-F07 渲染与复制 | 通过 | H5 浏览器：`## 示例` + 列表 + 代码块高亮；点「复制」按钮变「已复制」且页面不回弹（截图 `screenshots/h5-markdown-code-highlight.jpg`、`h5-markdown-code-copied.jpg`）；`build:h5` / `build:mp-weixin`（主包 204KB）/ `app-plus` 全通过 |
| A-F11 后端 | 通过 | pytest **33 passed**（新增 `tests/test_security.py` 6 项、`tests/test_config_guard.py` 4 项）；20 项冒烟全过（注册 201 / 重复 409 / 校验 422 / 登录 200 / 错密码 401 / me 401·200 / 越权读改删 404 / claim=1 / 游客聊天 `user_id=NULL` / 鉴权聊天归属正确） |
| A-F11 越权修复 | 通过 | 初版 `get_for_owner` 允许登录用户访问游客会话（冒烟抓到 bob 可读改）→ 改为登录用户仅自己的、游客仅 `user_id IS NULL`，复测全过 |
| A-F11 前端 | 通过 | H5 浏览器回归：游客对话 → 注册自动认领游客会话（DB `user_id` 正确）→ 退出回游客视角 → 重开弹层默认登录态 → 登录成功 → 带 token 的 SSE 对话新会话归属当前用户 → 失效 token 自动回游客（截图 `h5-login-modal.jpg`、`h5-logged-in-panel.jpg`） |
| A-F11 前端修复 | 通过 | 弹层关闭未复位导致二次打开停在注册态并残留用户名（误注册 `w5_uiw5_ui`）→ 每次打开默认登录态并清空输入；测试数据已清理 |
| C-F09 配置隔离 | 通过 | 规范 + `templates/env` 模板 + C 模板后端 `APP_ENV` 级联（`.env` → `.env.<APP_ENV>` → 进程环境变量）+ production 守卫 |
| C-F09 密钥守卫 | 通过 | A：`APP_ENV=production` 缺强 JWT 密钥 → 校验失败拒绝启动；注入 `openssl rand -hex 32` 后启动通过并输出 `APP_ENV=production`；B：`APP_ENV=production DEEPSEEK_API_KEY=` → 校验失败 |
| W4 遗留：小程序运行时问答 | 待补 | 微信开发者工具 GUI 已启动，需人工扫码登录后导入 `frontend/dist/build/mp-weixin` 发一条消息验证并截图 |

## 归档文件

- `openapi-ai-assistant.json` — 10 paths，tags：system / auth / chat / sessions（含 `/auth/register|login|me|claim-sessions` 与 sessions 的 `put/patch/delete`）
- `openapi-rag-knowledge-base.json` — 2 paths（system）
- `screenshots/h5-markdown-code-highlight.jpg` — 代码块高亮 + 复制按钮
- `screenshots/h5-markdown-code-copied.jpg` — 复制后「已复制」状态
- `screenshots/h5-login-modal.jpg` — 登录/注册弹层（默认登录态）
- `screenshots/h5-logged-in-panel.jpg` — 登录后会话面板（用户名 + 退出登录）

## 复核命令（在 workspace 根执行）

```bash
# 后端测试（33 项）
cd repos/ai-assistant/backend && ../../../.venv/bin/python -m pytest -q

# 生产守卫（期望失败 / 期望通过）
APP_ENV=production ../../../.venv/bin/python -c "from app.core.config import settings"
APP_ENV=production JWT_SECRET_KEY=$(openssl rand -hex 32) \
  ../../../.venv/bin/python -c "from app.core.config import settings; print(settings.APP_ENV)"

# 前端检查与三端构建
cd ../frontend && npm run type-check && npm run lint && npm run build:h5 && npm run build:mp-weixin
npx uni build -p app-plus
```
