# AI 工程脚手架 / 组件库（ai-engineering-scaffold）

项目 C：可复用的工程规范与资产。A / B 反向引用本仓库，形成"被依赖的叶子"。

## 内容

```
ai-engineering-scaffold/
├── docs/standards/           # 规范文档（分层 / 代码风格 / Git / OpenAPI）
│   ├── architecture.md
│   ├── code-style.md
│   ├── git-workflow.md
│   └── openapi.md
├── docs/evidence/            # 各周验收证据（W1 起）
├── templates/backend-fastapi/  # FastAPI 分层骨架模板
├── templates/env/            # 多环境配置模板（.env.development / .env.production，C-F09）
├── components/               # 可复用组件（W14 抽 3 组件）
├── docker/                   # Compose 编排（MySQL / Redis / Qdrant）
├── .github/workflows/        # CI（W7 起）
├── .githooks/                # commit-msg 校验钩子
├── .github/PULL_REQUEST_TEMPLATE.md
└── AGENTS.md
```

## 规范索引

- 分层约定：[docs/standards/architecture.md](docs/standards/architecture.md)
- 代码风格：[docs/standards/code-style.md](docs/standards/code-style.md)
- Git 协作：[docs/standards/git-workflow.md](docs/standards/git-workflow.md)
- OpenAPI：[docs/standards/openapi.md](docs/standards/openapi.md)
- 环境与密钥：[docs/standards/environment-config.md](docs/standards/environment-config.md)

## 验收证据

- [docs/evidence/w1/README.md](docs/evidence/w1/README.md)：W1 检验点核对（三服务 healthy / git 全 conventional / docs 可开）+ 复核命令 + A/B OpenAPI 快照
- [docs/evidence/w4/README.md](docs/evidence/w4/README.md)：W4 A-F06 多端适配（平台抽象层 / 设计令牌 / 分包 / 三端编译数据 + H5 回归截图 + OpenAPI 快照）
- [docs/evidence/w5/README.md](docs/evidence/w5/README.md)：W5 A-F07 Markdown+高亮 / A-F11 先体验后登录+JWT / C-F09 环境配置（pytest 33、冒烟与 H5 回归截图、OpenAPI 快照含 auth）
- [docs/evidence/w6/README.md](docs/evidence/w6/README.md)：W6 A-F08 上传+抽文本（txt/md/pdf/docx、file_ids 注入对话、H5 选择/拖拽+追问截图）/ A-F09 管理后台三页（强制分页、模型配置、4 张后台截图；OpenAPI 17 paths）

已完成：W1 分层 / 规范 / OpenAPI / Compose 编排；C-F09 多环境配置规范与 env 模板（dev/prod 隔离 + 密钥管理）。CI（W7）、组件（W14）随周补充。
