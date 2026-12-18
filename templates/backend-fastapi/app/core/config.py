"""应用配置：统一从环境变量 / 仓库根 .env 读取，禁止业务代码直接读 os.environ。"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 模板按 <repo>/backend/app/core/config.py 复制进项目后，parents[3] 即仓库根
REPO_ROOT = Path(__file__).resolve().parents[3]
ENV_FILE = REPO_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # 应用元信息（写入 OpenAPI 文档）
    APP_NAME: str = "FastAPI Backend"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = "最小可运行 FastAPI 后端模板：分层骨架 + 健康检查 + 统一错误响应"
    API_V1_PREFIX: str = "/api/v1"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
