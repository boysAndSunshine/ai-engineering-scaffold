"""应用配置：统一从环境变量 / 仓库根 env 读取，禁止业务代码直接读 os.environ。

加载顺序（后者覆盖前者）：代码默认值 < .env < .env.<APP_ENV> < 进程环境变量。
APP_ENV=production 时执行密钥安全校验（C-F09）：默认密钥 / 过短 / 必填缺失 → 拒绝启动。
"""
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _resolve_app_env() -> str:
    """进程环境变量 APP_ENV 决定加载 .env.<APP_ENV>；默认 development。"""
    raw = (os.getenv("APP_ENV") or "development").strip().lower()
    return raw if raw in ("development", "production") else "development"


APP_ENV_NAME = _resolve_app_env()
# 模板按 <repo>/backend/app/core/config.py 复制进项目后，parents[3] 即仓库根
REPO_ROOT = Path(__file__).resolve().parents[3]
ENV_FILES = (str(REPO_ROOT / ".env"), str(REPO_ROOT / f".env.{APP_ENV_NAME}"))

# 示例 / 默认密钥黑名单：production 下禁止使用
_INSECURE_SECRET_VALUES = {"", "change-me", "change-me-32bytes-min", "dev-only-secret-change-me-in-prod-32bytes-min"}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILES,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # 运行环境：development（本地）/ production（部署，启用密钥安全校验）
    APP_ENV: Literal["development", "production"] = APP_ENV_NAME

    # 应用元信息（写入 OpenAPI 文档）
    APP_NAME: str = "FastAPI Backend"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = "最小可运行 FastAPI 后端模板：分层骨架 + 健康检查 + 统一错误响应"
    API_V1_PREFIX: str = "/api/v1"

    # 密钥示例项：真实项目替换为所需密钥（JWT / DB / 外部 API Key）
    SECRET_KEY: str = "change-me-32bytes-min"

    @model_validator(mode="after")
    def _guard_production_secrets(self) -> "Settings":
        """生产环境 fail fast：禁止默认 / 过短密钥，必填缺失直接拒绝启动。"""
        if self.APP_ENV != "production":
            return self
        problems: list[str] = []
        if self.SECRET_KEY in _INSECURE_SECRET_VALUES or len(self.SECRET_KEY) < 32:
            problems.append("SECRET_KEY 必须为 ≥32 字节的随机密钥（不可用默认值）")
        if problems:
            raise ValueError("生产配置校验失败：" + "；".join(problems))
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
