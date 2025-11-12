from pydantic import Field

from app.core.config import ConfigBase


class AuthConfig(ConfigBase):
    secret_key: str = Field(alias="APP_SECRET_KEY")
    algorithm: str = Field(alias="ALGORITHM")
    access_token_expire_minutes: int = Field(alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    auth0_client_id: str = Field(alias="AUTH0_CLIENT_ID")
    auth0_client_secret: str = Field(alias="AUTH0_CLIENT_SECRET")
    auth0_domain: str = Field(alias="AUTH0_DOMAIN")
    auth0_audience: str = Field(alias="AUTH0_AUDIENCE")
    callback_url: str = Field(alias="CALLBACK_URL")
    token_url: str = Field(alias="TOKEN_URL")
    db_connection: str = Field(alias="AUTH0_DB_CONNECTION_NAME")
