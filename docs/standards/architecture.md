# 分层架构规范（C-F01）

## 后端七层（FastAPI）

| 层 | 目录 | 职责 | 禁止 |
|----|------|------|------|
| 接口层 | `api/` | 路由、参数绑定、状态码 | 写业务逻辑 |
| 业务层 | `services/` | 业务逻辑、外部调用、流程编排 | 直接拼 SQL |
| 数据访问 | `repositories/` | 数据读写封装 | 业务判断 |
| 模型层 | `models/` | 数据库表模型 | 对外暴露 |
| 出入参 | `schemas/` | Pydantic 请求 / 响应模型 | — |
| 横切 | `core/` | 配置 / 日志 / 异常 | 业务依赖 |
| 连接 | `db/` | 连接与 Session 管理 | — |

依赖方向：`api → services → repositories → models`；`api` 不得直接调 `repositories`。

## 模板

`templates/backend-fastapi/` 为最小可复制骨架，A / B 两项目按此结构初始化。
