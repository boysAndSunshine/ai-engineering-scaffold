# docker/

三服务基础设施编排（C-F04）：MySQL 8.0 + Redis 7 + Qdrant。A / B 两项目共用，统一放在 C 仓库维护（避免各仓库各一份导致漂移）。

## 文件

| 文件 | 作用 |
|------|------|
| `docker-compose.yml` | 三服务定义：端口映射、数据卷、healthcheck、统一网络 `aijob-net` |
| `.env.example` | 端口 / 密码变量模板，复制为 `.env` 使用（`.env` 不入库） |
| `mysql/init/01_databases.sql` | 首次启动建库：`ai_assistant`（A）/ `rag_kb`（B） |

## 快速开始

```bash
cd docker
cp .env.example .env        # 按需修改端口 / 密码
docker compose up -d
docker compose ps           # 三服务 STATE 应为 healthy
```

## 连接串（应用侧 .env 默认值）

- MySQL：`mysql+pymysql://root:root@localhost:3306/ai_assistant`（B 用 `rag_kb`）
- Redis：`redis://localhost:6380/0`（宿主机 6379 常被本机 Redis 占用，Compose 映射到 6380，见 `.env.example`）
- Qdrant：`http://localhost:6333`

## 检验

- `docker compose ps`：三服务 `STATUS` 均为 `Up (healthy)`
- `docker compose exec mysql mysqladmin ping -uroot -proot` → `mysqld is alive`
- `docker compose exec redis redis-cli ping` → `PONG`
- `curl -s http://127.0.0.1:6333/readyz` → `all shards are ready`
