# AGENTS.md — ai-engineering-scaffold

## 技术栈
- 规范源：Python 3.13 + FastAPI 分层模板；前端 uni-app（Vue3 + TS）
- 基础设施：Docker Compose（MySQL / Redis / Qdrant）、GitHub Actions
- 环境：共享 venv（工作区根 `.venv`），装包用清华源

## 目录约定
- `docs/standards/` 是规范唯一来源：分层 / 代码风格 / Git 协作 / OpenAPI
- `templates/backend-fastapi/` 是可复制的最小后端骨架
- `components/` 放跨项目复用组件（W14 抽 3 个，每个含示例 + README）
- 规范变更须同步 A（ai-assistant）、B（rag-knowledge-base）两仓库

## commit 规范
- Conventional Commits：`<type>(<scope>): <subject>`
- type：feat | fix | docs | style | refactor | perf | test | build | ci | chore | revert
- 示例：`docs(standards): add git workflow guide`
- 已启用校验：`git config core.hooksPath .githooks`

## 测试命令
- 模板内测试：`cd templates/backend-fastapi && ../../../../.venv/bin/python -m pytest`
- 根级无测试；CI 接入后由 workflow 统一执行
