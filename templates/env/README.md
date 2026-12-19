# env 模板（C-F09）

多环境配置模板，规范见 `docs/standards/environment-config.md`。

- `.env.development.example`：本地开发默认值（可含弱口令）
- `.env.production.example`：生产变量清单与占位符（禁止填写真实密钥）

复制到项目仓库根后改名使用（`.env` / `.env.development` / `.env.production`），真实 env 文件不入库。
