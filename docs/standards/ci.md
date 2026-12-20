# CI 规范（C-F05）

## 流水线阶段

`lint → test → build → image`（镜像阶段 W14 补 Dockerfile + buildx）

| 阶段 | A ai-assistant | B rag-knowledge-base | C ai-engineering-scaffold |
|---|---|---|---|
| lint | frontend `eslint` + `prettier --check` + `vue-tsc` | —（W9 起测试补充） | —（规范文档存在性检查） |
| test | `backend-test`：pytest（48 项） | `backend-test`：pytest（最小冒烟 2 项） | `template-test`：模板 pytest（2 项） |
| build | `frontend`：build:h5；`admin`：vue-tsc + vite build；`desktop-check`：`node --check` 主进程/preload | — | `compose-config`：`docker compose config -q` |
| image | W14 起 docker build A / B | W14 起 | W14 起 |

## Workflow 位置

- 三个仓库各维护 `.github/workflows/ci.yml`，触发：`push`（main）+ `pull_request`
- 并发控制：同 ref 只保留最新一次运行（`concurrency`）
- 本地等效执行：`scripts/ci-local.sh`（在 C 仓库，按同顺序跑完所有 job 命令，退出码即结论）

## 分支保护（main，上 GitHub 后开启）

在仓库 Settings → Branches → Add branch protection rule：

1. Branch name pattern：`main`
2. 勾选 **Require a pull request before merging**（个人作品集允许 0 approval，仅保留 PR 流程与记录）
3. 勾选 **Require status checks to pass before merging**，必选检查：
   - ai-assistant：`backend-test`、`frontend`、`admin`、`desktop-check`
   - rag-knowledge-base：`backend-test`
   - ai-engineering-scaffold：`template-test`、`compose-config`、`standards-check`
4. 勾选 **Require branches to be up to date before merging**
5. 勾选 **Do not allow force pushes** / 禁止直接 push 到 main（由管理员例外）

> 当前三仓库仅本地 git，无 remote；W8 / W15 推 GitHub 公开仓库后按上述步骤开启。本规范归档于 C，属于「工程化取信」的可展示证据。
