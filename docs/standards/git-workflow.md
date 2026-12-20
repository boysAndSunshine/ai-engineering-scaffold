# Git 协作规范（C-F02）

## 分支策略

- `main` 始终可运行，不直接提交
- 功能分支：`feat/<scope>-<desc>`，修复分支：`fix/<scope>-<desc>`，杂项：`chore/<desc>`
- 合并前走 PR + 自查清单；合并用 squash，保持线性历史

## Conventional Commits

格式：`<type>(<scope>): <subject>`

| type | 用途 |
|------|------|
| feat | 新功能 |
| fix | 修复缺陷 |
| docs | 文档 |
| style | 格式（不改逻辑） |
| refactor | 重构 |
| perf | 性能 |
| test | 测试 |
| build | 构建 / 依赖 |
| ci | CI 配置 |
| chore | 杂项 |
| revert | 回滚 |

- 示例：`feat(chat): add SSE streaming endpoint`
- 破坏性变更在 type 后加 `!`，并在正文写 `BREAKING CHANGE:`
- 由 `.githooks/commit-msg` 校验（`git config core.hooksPath .githooks` 启用）

## PR / Review 约定

- PR 标题同 commit 规范；描述填变更内容 + 自查清单
- AI 辅助产出必须人工复核后在 PR 中注明（C-F06 协作记录）
- 排障类变更附五段式记录（现象 / 定位 / 根因 / 修复 / 预防）

## 分支保护（main）

- `main` 启用分支保护：必须走 PR + CI 全绿（必选 checks 见 `docs/standards/ci.md`）+ 禁止强推
- 未通过 CI 的提交不得合并；紧急修复同样走 PR 并在正文说明原因
- 三仓库配置一致；新仓库初始化时同步 `.github/workflows/ci.yml` 与分支保护
