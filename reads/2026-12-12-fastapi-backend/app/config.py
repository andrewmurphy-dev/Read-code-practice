from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="READLOG_")

    api_key: SecretStr
    database_url: str = "sqlite+aiosqlite:///./readlog.db"
