# 多环境配置与密钥管理（C-F09）

只做 **dev / prod** 两个环境（staging 预留不实现），用单一开关 `APP_ENV` 切换，不改代码。

## 环境划分

| 环境 | APP_ENV | 用途 | 配置文件 |
|---|---|---|---|
| 开发 | `development`（默认） | 本地开发、单元测试 | `.env`（从 `.env.example` 复制）；可用 `.env.development` 覆盖 |
| 生产 | `production` | 部署 / 演示环境 | 平台注入环境变量（首选）或挂载 `.env.production`（不入库） |

**加载优先级**（后者覆盖前者）：代码默认值 < `.env` < `.env.<APP_ENV>` < 进程环境变量。

> 说明：`.env.<APP_ENV>` 的文件名由**进程环境变量** `APP_ENV` 决定；因此部署时必须显式注入 `APP_ENV=production`。

## 文件约定

- 入库的只有模板：`.env.example`、`.env.development.example`、`.env.production.example`（只放占位符或本地开发弱值）
- 真实 `.env` / `.env.production` 一律不入库（`.gitignore` 忽略 `.env`、`.env.*`，仅放行 `*.example`）
- 模板集中在 `templates/env/`，新项目复制到仓库根后按需改名；`docker/.env` 走同一规则（见 `docker/.env.example`）

## 密钥管理红线

1. **禁止硬编码密钥**：代码、注释、测试、Dockerfile、前端 `VITE_*` 中不得出现真实 Key / 密码 / 私钥
2. **生产密钥只来自环境变量 / 平台 Secrets**（云厂商 Secrets Manager、CI Secrets），由部署者注入
3. **不回显完整值**：日志、报错、文档中不打印完整密钥（最多后 4 位或哈希指纹）
4. **生产启动自检（fail fast）**：`APP_ENV=production` 时，使用示例/默认密钥、密钥长度不足（< 32 字节）或必填密钥为空 → 主动抛错拒绝启动
5. **轮换**：`JWT_SECRET_KEY`、数据库密码、LLM Key 定期轮换；JWT 密钥轮换后旧 token 全部失效（用户重新登录）
6. **CI 密钥扫描**（W15）：提交前扫描 `sk-`、`sk-ant-`、`-----BEGIN ... PRIVATE KEY-----` 等模式

## 必填项（A 项目示例）

| 变量 | dev 默认 | production 要求 |
|---|---|---|
| `APP_ENV` | `development` | `production` |
| `JWT_SECRET_KEY` | 开发占位（≥32 字节） | 必须替换为随机密钥（≥32 字节，非默认值） |
| `DEEPSEEK_API_KEY` | 空 | 必填（LLM 调用） |
| `DATABASE_URL` | 空 | 必填（MySQL） |
| `REDIS_URL` | 空 | 部署时注入 |

## 校验命令（A 项目 `backend/` 目录）

```bash
# 生产守卫：应报错退出（缺生产密钥 / 仍为默认值）
APP_ENV=production ../../../.venv/bin/python -c "from app.core.config import settings"

# 正确注入后应通过
APP_ENV=production \
  JWT_SECRET_KEY=$(openssl rand -hex 32) \
  DEEPSEEK_API_KEY=xxx \
  DATABASE_URL='mysql+aiomysql://user:pass@host:3306/ai_assistant?charset=utf8mb4' \
  ../../../.venv/bin/python -c "from app.core.config import settings; print(settings.APP_ENV)"
```
