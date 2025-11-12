from pydantic import Field

from app.core.config import ConfigBase


class DbSettings(ConfigBase):
    db_url: str = Field(alias="DB_URL")
