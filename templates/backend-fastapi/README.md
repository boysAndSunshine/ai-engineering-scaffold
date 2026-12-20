# backend-fastapi 模板

最小可运行 FastAPI 后端骨架（七层）：`api / core / models / schemas / services / repositories / db`。
复制到项目 `<repo>/backend/` 后即为可运行的最小应用，A / B 项目按同一结构对齐。

## 快速开始

```bash
# 在模板目录内冒烟（依赖装在共享 venv：工作区根 .venv）
cd templates/backend-fastapi
../../../../.venv/bin/uvicorn app.main:app --port 8000

# 模板内测试（pytest）
../../../../.venv/bin/python -m pytest -q

# 验证
curl http://127.0.0.1:8000/health        # {"status":"ok","version":"0.1.0"}
open http://127.0.0.1:8000/docs          # Swagger UI（/redoc、/openapi.json 同）
curl http://127.0.0.1:8000/no-such-route # {"code":404,"message":"Not Found","detail":null}
```

## 已内置

- `app/main.py`：`create_app()` 注入 `APP_NAME / APP_VERSION / APP_DESCRIPTION`，注册 `/api/v1` 路由与顶层 `/health`，统一异常处理器（HTTPException → `ErrorResponse`，422 校验错同）
- `app/core/config.py`：`pydantic-settings` 读取 `.env` + `.env.<APP_ENV>`（`APP_ENV=development|production`，按 `<repo>/backend/` 布局复制后生效）；`production` 启动期校验密钥（默认 / 过短即拒绝启动，C-F09）
- `app/schemas/common.py`：`ApiResponse[T]` / `ErrorResponse` / `HealthResponse`
- `app/api/v1/health.py` + `api/v1/__init__.py`：健康检查路由与 v1 路由聚合
- `requirements.txt`：最小依赖集

## 复制到新项目

1. 把本目录内容复制到 `<repo>/backend/`
2. 新增业务路由放 `app/api/v1/`，并在 `app/api/v1/__init__.py` 聚合
3. 新错误通过异常处理链自动转换，禁止在路由里手拼错误 JSON（见 `docs/standards/openapi.md`）

待补（随周迭代）：`db/` 连接管理、日志与中间件。
