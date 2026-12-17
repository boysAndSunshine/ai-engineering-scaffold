# OpenAPI 规范（C-F03）

约定后端接口文档与出入参的统一标准，A / B 两项目共同遵守。文档由 FastAPI 自动生成，不手写 YAML。

## 文档入口

| 路径 | 用途 |
|------|------|
| `/openapi.json` | OpenAPI 3.1 机器可读描述（CI 可校验） |
| `/docs` | Swagger UI（联调、演示用） |
| `/redoc` | ReDoc（只读视图） |

## 应用元信息（必填）

在 `create_app()` 中通过配置注入：

- `title`：服务名（来自 `core/config.py` 的 `APP_NAME`）
- `version`：语义化版本（`APP_VERSION`）
- `description`：一句话说明服务边界
- `openapi_tags`：按领域分组（system / chat / session / files …）

## 路由规范

- 统一前缀 `/api/v1`（`settings.API_V1_PREFIX`）；探活 `/health` 可另挂顶层
- 每个路由必须带 `response_model` + `summary` + `tags`
- 参数一律用 Pydantic 模型绑定，禁止裸 `dict`
- 路径：小写复数名词（`/chats/{chat_id}/messages`）；动作型子资源用动词（`/chats/{chat_id}/stop`）
- 状态码：200 成功 / 400 参数错误 / 401 未登录 / 403 越权 / 404 不存在 / 422 校验失败 / 500 服务异常

## 出入参模型

所有模型放 `backend/app/schemas/`，命名：`XxxRequest` / `XxxResponse` / 领域对象。

| 模型 | 用途 | 结构 |
|------|------|------|
| `ApiResponse[T]` | 业务成功响应包裹 | `{code: 0, message: "ok", data: T}` |
| `ErrorResponse` | 统一错误响应 | `{code: 状态码, message: 错误信息, detail?: 详细}` |
| `HealthResponse` | 探活响应 | `{status: "ok", version: "1.0.0"}` |

- 每个字段写 `description` 与 `examples`，方便 Swagger 直接试调
- 错误响应由 `main.py` 异常处理器统一转换（HTTPException / 422 校验错），业务层不手拼错误 JSON

## 验收自检

- `/docs` 返回 200，页面可见 title / version / 分组
- `/openapi.json` 返回 200，且 `info.title`、`info.version`、`tags` 非空
- 每个路由带 response_model 与 summary；`api/v1/` 下不出现裸 dict 返回
