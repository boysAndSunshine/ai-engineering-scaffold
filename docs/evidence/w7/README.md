# W7 验收证据（A V1.1-3 [M2] · A-F10 Electron / C-F05 CI / A 回归测试 / 135s 演示脚本）

- 归档日期：2026-12-20（W7）
- 覆盖：A-F10 Electron 桌面端（第四端）；C-F05 GitHub Actions CI 三仓库；A 端到端回归测试；135 秒四段演示脚本定稿
- 结论：四端齐（Electron 运行通过 + H5 / 小程序 / APP 构建通过）；CI 本地等效全绿（云端 Actions 待推送 GitHub 后运行）；回归 35/35；演示脚本覆盖四段

## 交付物与提交

| 项 | 位置 | 提交 |
|---|---|---|
| Electron 主进程/预加载 | `repos/ai-assistant/desktop/{main.js,preload.js,package.json,README.md}`（本地静态服务 + 菜单快捷键 + IPC 通知/本地文件 + smoke 模式） | A `c08a648` |
| 渲染层桌面桥接 | `frontend/src/platform/desktop.ts`；`platform/upload.ts` 桌面选文件分支；`pages/index/index.vue` 快捷键/通知/布局高度修正 | A `c08a648` |
| 桌面端 CORS | `backend/app/core/config.py` `CORS_ALLOW_ORIGIN_REGEX` + `main.py` `allow_origin_regex`（放行本机回环随机端口） | A `c08a648` |
| A 回归测试 | `repos/ai-assistant/scripts/regression_smoke.py`（35 项：健康/鉴权/会话/文件/SSE/附件问答/归属隔离/管理后台） | A `4756a18` |
| CI（A） | `.github/workflows/ci.yml`：`backend-test` / `frontend` / `admin` / `desktop-check` | A `244d0ba` |
| 135s 演示脚本 | `repos/ai-assistant/docs/demo-script-135s.md`（四段：H5 / 小程序 / APP / Electron + 开场 + GitHub 收尾 + 应急预案） | A `230bff5` |
| CI（B） | `.github/workflows/ci.yml` + `requirements-dev.txt` | B `321156e` |
| CI（C）与规范 | `.github/workflows/ci.yml`；`docs/standards/ci.md`；`docs/standards/git-workflow.md` 分支保护；`scripts/ci-local.sh` | C `4dee3a3` |

## 验收核对

| 项 | 结果 | 证据 |
|---|---|---|
| W7 检验点①：四端齐 | 通过 | Electron 运行 smoke：窗口 title「AI 智能助手」、`hasBridge/hasNotify/hasPickFile/hasShortcut/hasComposer` 全 true、`notified: true`、页面从本地静态服务加载（`http://127.0.0.1:<随机端口>/#/`）；截图 `screenshots/electron-window.png`；H5 `build:h5`、小程序 `build:mp-weixin`（主包 232KB）、APP `build:app` 均通过 |
| W7 检验点②：CI 绿 | 通过（本地等效） | 三仓库 workflow YAML 校验通过（A: 4 jobs / B: 1 / C: 3）；`bash scripts/ci-local.sh` 8 步全过 → 日志 `ci-local.log` 末行 `CI LOCAL: ALL GREEN`（C 模板 2、A 48、B 2 passed；A frontend lint/type-check/format/build:h5；A admin build；desktop node --check） |
| W7 检验点③：脚本覆盖四段 | 通过 | `docs/demo-script-135s.md` 时间轴：开场 15s → ①H5 30s → ②小程序 25s → ③APP 20s → ④Electron 25s → GitHub 收尾 20s = 135s；每段含操作+口播+核对点；含录制前检查清单与 5 条应急预案 |
| A 回归测试 | 通过 | `.venv/bin/python repos/ai-assistant/scripts/regression_smoke.py` → **35/35 passed**（日志 `regression-smoke.log`）：健康/统一错误、注册 201/重复 409/错密 401/登录/JWT/me、会话 CRUD+越权 404+分页 422、上传 201/越权 404/415/422、SSE meta→delta→done、附件问答含 `REG-2026`+`陈默` 且追问 `2026-07-01`、对话越权 404、历史 6 条、admin 401/200/分页 422/config GET、软删 204 |
| Electron 快捷键 | 通过（桥接级） | 菜单加速键 `Cmd/Ctrl+N`（新对话）/`O`（本地文件）/`K`（聚焦输入）→ `webContents.send('desktop:shortcut')` → preload `onShortcut` → 渲染层 `handleDesktopShortcut`；smoke 校验 `hasShortcut: true` |
| Electron 系统通知 | 通过 | `window.desktop.notify("冒烟测试", …)` IPC → `Notification.show()`；smoke 返回 `notified: true` |
| Electron 本地文件 | 通过（通道级） | `pickLocalFile` IPC → `dialog.showOpenDialog` + 读文件 ≤10MB → base64 → 渲染层转 `File` 走 W6 已验证的 XHR 上传通道；smoke 校验 `hasPickFile: true`（真实文件对话框未自动化点击） |
| 四端编译回归 | 通过 | W7 改动后 `build:h5`（Electron 复用）、`build:mp-weixin`（232KB）、`build:app` 均 `DONE Build complete.` |

## 归档文件

- `openapi-ai-assistant.json` — A 当前 OpenAPI 17 paths（与 W6 一致）
- `openapi-rag-knowledge-base.json` — B 当前 OpenAPI 2 paths
- `screenshots/electron-window.png` — Electron 桌面端窗口运行截图（smoke 自动截取）
- `ci-local.log` — 本地等效 CI 8 步全流程输出（末尾 `CI LOCAL: ALL GREEN`）
- `regression-smoke.log` — A 端到端回归 35 项 PASS 明细

## 已知边界

- 三仓库当前仅本地 git（无 remote），**GitHub Actions 尚未在云端实际运行**；workflow YAML 已校验、本地等效全绿，推送公开仓库后按 `docs/standards/ci.md` 开启 main 分支保护与必选 checks
- Electron 二进制未入库（`desktop/node_modules` 忽略）；CI 对 Electron 只做 `node --check` 语法检查；未做 dmg 打包/签名/自动更新（规划：Electron 不做自动更新）
- 本机终端若继承 `ELECTRON_RUN_AS_NODE=1`，需 `env -u ELECTRON_RUN_AS_NODE npm start`（README 已注明）
- 小程序 / APP 运行时仍沿用 W4 降级说明（构建通过 + 平台分支代码证据；小程序待人工扫码补录）
- 回归测试创建的用户/文件/会话为真实库数据，跑完已清理（测试数据不入库）

## 复核命令（在 workspace 根执行）

```bash
# A 回归冒烟（需后端 8000 运行，数据清理前）
.venv/bin/python repos/ai-assistant/scripts/regression_smoke.py

# 本地等效 CI（8 步）
bash repos/ai-engineering-scaffold/scripts/ci-local.sh

# Electron 冒烟（需先 build:h5 与后端运行）
cd repos/ai-assistant/desktop && env -u ELECTRON_RUN_AS_NODE npm run smoke

# 桌面端与三端编译
cd repos/ai-assistant/frontend && npm run build:h5 && npx uni build -p mp-weixin && npx uni build -p app-plus
```
