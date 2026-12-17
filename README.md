# AI 工程脚手架 / 组件库（ai-engineering-scaffold）

项目 C：可复用的工程规范与资产。A / B 反向引用本仓库，形成"被依赖的叶子"。

## 内容

```
ai-engineering-scaffold/
├── docs/standards/           # 规范文档（分层 / 代码风格 / Git 协作）
│   ├── architecture.md
│   ├── code-style.md
│   └── git-workflow.md
├── templates/backend-fastapi/  # FastAPI 分层骨架模板
├── components/               # 可复用组件（W14 抽 3 组件）
├── docker/                   # Compose 编排（W1D4 起）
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

W1 骨架阶段，CI / 组件 / Compose 随周补充。
