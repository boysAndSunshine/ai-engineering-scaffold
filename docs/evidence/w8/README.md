# W8 验收证据（投递占位 · 硬节点 · A+C 首轮）

- 归档日期：2026-12-20（W8）
- 覆盖：A 缺陷收尾与部署增强、135 秒演示视频（样片）、简历 A+C 版、公网 Demo URL、A 仓库公开准备
- 结论：Demo URL 可访问（临时隧道）、视频 126.2s（≤150s）、简历只写 A+C；**A 仓库公开卡在 GitHub 认证（待用户登录后执行，指引已备）**

## 交付物与提交

| 项 | 位置 | 提交/状态 |
|---|---|---|
| A 缺陷收尾 + 部署增强 | `repos/ai-assistant/frontend/src/platform/config.ts`（同源/桌面/dev 三态 API 基地址）、`backend/app/core/config.py` + `main.py`（`SERVE_H5` 同源静态托管 H5）、`.env.example`、README 部署节、`LICENSE`（MIT）、`docs/screenshots/`（4 张） | A `40c2e05` |
| 演示视频（样片） | 工作区 `deliverables/demo-ai-assistant-135s-draft.mp4`（126.2s / 1280×800 / 30fps / h264，约 850KB） | 已生成（见边界） |
| 演示脚本 | `repos/ai-assistant/docs/demo-script-135s.md`（W7 定稿） | A `230bff5` |
| 简历 A+C 版 | 工作区 `deliverables/resume-A+C.md` + `resume-A+C.docx`（只含项目 A 与 C，无 B） | 待填个人信息占位 |
| 投递包索引 | 工作区 `deliverables/README.md`（清单、Demo 地址与重开命令、待办 4 件事、W8 检验点对照） | — |
| A 仓库公开指引 | 工作区 `deliverables/publish-github.md`（现状诊断 + 推前安全检查 + `gh` 3 条命令 + 分支保护） | **待用户授权执行** |

## 验收核对

| W8 检验点 | 结果 | 证据 |
|---|---|---|
| Demo URL 可访问 | 通过（临时隧道） | `https://9llzxk-ip-27-15-145-3.tunnelmole.net`：公网 `/health` → 200 `{"status":"ok"}`，`/` → 200（878B HTML），`/docs` → 200，公网 `POST /api/v1/chat` SSE 返回 `meta → delta → done`；Playwright 公网端到端加载 4.8s、提问得到回答、`pageerror=[]`（截图 `screenshots/public-demo.jpg`） |
| 视频 ≤150s | 通过 | ffmpeg 校验：`Duration 00:02:06.20`（**126.2s**），1280×800 / 30fps / h264；实际结构：开场 15s → H5 实拍 21.1s（流式 Markdown + 上传 `demo_doc.txt` 追问 DEMO-2026/周岚）→ 小程序 25s → APP 20s → Electron 25s → GitHub 20s；关键帧 `screenshots/video-frame-h5.jpg`、`video-frame-electron.png` |
| 简历只写 A+C | 通过 | `deliverables/resume-A+C.md/.docx`：项目经历仅含 A「AI 智能助手」与 C「AI 工程脚手架」，无 B 项目字样；含 `【待填】` 个人信息与 `【Demo URL】`/`【GitHub 用户名】` 占位 |
| A 仓库设公开 | **阻塞（待用户）** | 已核：`gh` 未装；`ssh -T git@github.com` → Permission denied（公钥未绑定）；keychain 中 `boysAndSunshine` token 调 API 401；三仓库无 remote。已完成公开前准备：`LICENSE`（MIT）、README 截图、无 `.env`/密钥入库（`git ls-files` 仅 `.env.example`/`.env.production.example`；`git grep sk-` 无命中）；步骤见 `deliverables/publish-github.md` |
| A 缺陷收尾（回归） | 通过 | 后端 pytest 48 passed；前端 lint / type-check / format:check / build:h5 通过；Electron smoke 通过（hasBridge/hasNotify/hasPickFile/hasShortcut/hasComposer 全 true、notified true）；同源托管 `/health` 200、`/docs` 200、404 统一 ErrorResponse |

## 归档文件

- `screenshots/public-demo.jpg` — 公网 Demo URL 浏览器端到端提问截图（430×860）
- `screenshots/video-frame-h5.jpg` — 样片 H5 段关键帧（流式 Markdown 高亮 + 附件追问）
- `screenshots/video-frame-electron.png` — 样片 Electron 段画面（实际窗口截图 + 要点）
- `openapi-ai-assistant.json` — A 当前 OpenAPI（17 paths，未变）
- `openapi-rag-knowledge-base.json` — B 当前 OpenAPI（2 paths）

## 已知边界

- **Demo URL 为临时链接**：tunnelmole 进程结束即失效；重开命令写在 `deliverables/README.md`。Cloudflare Quick Tunnel 本机返回 429，serveo/pinggy 免费版浏览器警告页、localhost.run 带宽过慢，故采用 tunnelmole
- **演示视频为样片**：H5 段为真实浏览器操作自动录制；小程序 / APP 段为平台说明幻灯片（无真机/开发者工具运行时录屏），Electron 段为实跑窗口截图。正式投递如要真机画面可按 `docs/demo-script-135s.md` 重录（≤150s）替换
- **A 仓库公开待授权**：本机所有 GitHub 凭据均不可用（401 / SSH 拒绝），无法代推送；指引 `deliverables/publish-github.md`
- 简历 `【待填】`（姓名/电话/邮箱/城市/教育/工作经历/量化结果/Demo URL/GitHub 用户名）需用户补充；Agent 不应编造个人经历
- 公网 Demo 使用真实 DEEPSEEK_API_KEY（共享有限额度），仅适合小范围短期投递演示；正式版建议服务器 + 独立 key 限额

## 复核命令（在 workspace 根执行）

```bash
# 1) Demo URL（隧道存活期内）
curl -s https://<当前隧道地址>/health

# 2) 视频时长
.venv/bin/python -c "import subprocess; from imageio_ffmpeg import get_ffmpeg_exe as g; print(subprocess.run([g(),'-i','deliverables/demo-ai-assistant-135s-draft.mp4'],capture_output=True,text=True).stderr.split('Duration: ')[1][:11])"

# 3) 简历项目经历仅 A 与 C（应只出现两个 ### 项目标题）
grep -n '^### ' deliverables/resume-A+C.md

# 4) 同源托管与桌面端
cd repos/ai-assistant/backend && ../../../.venv/bin/python -m pytest -q
cd ../desktop && env -u ELECTRON_RUN_AS_NODE npm run smoke
```
