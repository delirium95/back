from pydantic import Field

from app.core.config import ConfigBase


class RedisSettings(ConfigBase):
    redis_url: str = Field(alias="REDIS_URL")
