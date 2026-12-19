# W4 验收证据（A V1.0-3 · A-F06 多端适配）

- 归档日期：2026-12-19（W4 启动日）
- 覆盖：A-F06 一套代码多端适配（条件编译 / 平台抽象层 / 设计令牌 / 分包配置）
- 结论：H5 端问答已实跑通过；H5 / 微信小程序 / APP 三端编译全部通过；小程序主包 140KB（限额 2MB）；小程序 / APP 运行时问答待人工登录开发者工具或真机后补

## 交付物（A 仓库提交 `7bafacf` / `9be6332`）

| 项 | 位置 |
|---|---|
| 设计令牌 | `frontend/src/styles/tokens.scss`（经 `uni.scss` 全局注入，颜色/字号/间距/圆角/阴影） |
| 平台抽象层 | `frontend/src/platform/`（`index` / `config` / `errors` / `types` + `transports/{fetch,uni}-transport`） |
| 流式 UTF-8 解码 | `frontend/src/utils/utf8.ts`（处理 chunk 切在多字节字符中间） |
| 业务 API 改造 | `frontend/src/api/chat.ts`、`api/sessions.ts` 只依赖 platform，不直接调 fetch / uni.request |
| 分包 | `pages.json` 的 `subPackages` → `subpackages/about`（关于页）；`pages/index/index.vue` 会话面板加「关于本应用」入口 |
| 小程序配置 | `manifest.json` appid=`touristappid`、`optimization.subPackages`、`lazyCodeLoading: requiredComponents` |
| 跨端兼容 | 后端 `PUT /api/v1/sessions/{id}` 别名（微信 `wx.request` 不支持 PATCH；原 PATCH 保留） |

## 验收核对

| 项 | 结果 | 证据 |
|---|---|---|
| H5 问答（浏览器回归） | 通过 | `localhost:5173` 发「只回复四个字：多端适配」→ 流式回复「多端适配」；截图 `screenshots/h5-chat.jpg`、`h5-session-panel.jpg`、`h5-about.jpg`（关于页平台显示 H5） |
| 微信小程序编译 | 通过 | `npm run build:mp-weixin`；`app.json` 含 `subPackages`；主包 140KB（≤2MB）、分包 16KB；`platform/index.js` 只引 `uni-transport`，含 `onChunkReceived`、无 `getReader`；`project.config.json` appid=`touristappid` |
| APP 编译 | 通过 | `npx uni build -p app-plus` → `dist/build/app`；`app-service.js` 含 `XMLHttpRequest`（1）、无 `onChunkReceived`（0）、无 `getReader`（0） |
| H5 编译 / 裁剪 | 通过 | `npm run build:h5`；产物含 `getReader`；`PLATFORM_NAME` 按端裁剪 |
| UTF-8 流式解码 | 通过 | 1/2/3/5/7/16 字节步长切分 + 跨 emoji 切分，解码结果与原文一致 |
| PUT 重命名别名 | 通过 | PUT 200 / PATCH 200 均可用；pytest 23 passed；OpenAPI `sessions/{session_id}` 含 `put`/`patch`/`delete` |
| 小程序运行时问答 | 待补 | 微信开发者工具已装（`wechatwebdevtools.app`）；CLI 启动 GUI 后需扫码登录，本次未完成 |
| APP 运行时问答 | 待补（环境受限） | 本机无 AVD / 真机（`adb devices` 为空），按规划书「视环境可编译 + 截图/录屏」降级为编译产物 + 代码分支证据 |

## 归档文件

- `openapi-ai-assistant.json` — A 仓库 OpenAPI（6 paths，sessions 含 PUT）
- `openapi-rag-knowledge-base.json` — B 仓库 OpenAPI（2 paths）
- `screenshots/h5-chat.jpg` — H5 流式问答回归
- `screenshots/h5-session-panel.jpg` — 会话面板 + 关于入口
- `screenshots/h5-about.jpg` — 分包「关于」页

## 复核命令（在 workspace 根执行）

```bash
# H5 开发回归
cd repos/ai-assistant/frontend && npm run dev:h5      # http://localhost:5173

# 三端构建
npm run build:h5
npm run build:mp-weixin
npx uni build -p app-plus

# 小程序主包 / 分包体积
find dist/build/mp-weixin -path '*/subpackages' -prune -o -type f -print0 | xargs -0 du -ck | tail -1   # 约 140KB
du -sk dist/build/mp-weixin/subpackages                                                               # 约 16KB

# 后端 PUT 别名 + 回归
cd repos/ai-assistant/backend && ../../../.venv/bin/python -m pytest -q    # 23 passed
curl -X PUT http://127.0.0.1:8000/api/v1/sessions/<id> -H 'Content-Type: application/json' -d '{"title":"改名"}'
```
