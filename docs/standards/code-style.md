# 代码风格与命名约定（C-F01）

## Python

- 遵循 PEP 8；格式化交给 ruff / black（W14 统一接入）
- 模块 / 包：`snake_case`；类：`PascalCase`；常量：`UPPER_SNAKE_CASE`
- 函数：动词开头；公共函数必须写类型注解与 docstring
- 禁止：`print` 调试遗留（用 `core/logging`）、硬编码密钥（走配置 + `.env`）

## 前端（uni-app / Vue3 + TS）

- 组件文件名：`PascalCase.vue`；工具模块：`kebab-case.ts`
- 组件 props 必须声明类型；事件用 `emit` 显式声明
- ESLint + Prettier 在 W1D6 初始化前端时接入
- 平台差异走条件编译或 `platform/` 抽象层，不散落在业务代码

## 目录分层

- 后端统一七层：`api / core / models / schemas / services / repositories / db`（见 architecture.md）
- 禁止跨层反向依赖；配置一律经 `core/config.py`
