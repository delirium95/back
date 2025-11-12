from pydantic import Field

from app.core.auth_config import AuthConfig
from app.core.config import ConfigBase
from app.core.db_config import DbSettings
from app.core.redis_config import RedisSettings


class AppSettings(ConfigBase):
    host: str = Field("127.0.0.1", alias="HOST")
    port: int = Field(8000, alias="PORT")
    mode: str = Field("dev", alias="MODE")
    allowed_origins: list[str] = Field(default_factory=list, alias="ALLOWED_ORIGINS")

    db: DbSettings = Field(default_factory=DbSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    auth: AuthConfig = Field(default_factory=AuthConfig)

    @property
    def reload(self) -> bool:
        return self.mode == "dev"


app_settings: AppSettings = AppSettings()
