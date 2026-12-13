from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    secret_key: str
    superuser_login: str
    superuser_password: str
    tz_name: str = 'Europe/Moscow'

    # Observability
    sentry_dsn: str | None = None

    # GOOGLE
    calendar_id: str
    google_client_id: str
    google_client_secret: str

    @property
    def client_creds(self) -> dict:
        return {
            'client_id': self.google_client_id,
            'client_secret': self.google_client_secret,
        }

    # DB
    db_host: str
    db_port: int
    postgres_password: str
    postgres_user: str
    postgres_db: str

    @property
    def db_uri(self) -> str:
        return f'postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.db_host}:{self.db_port}/{self.postgres_db}'

    model_config = SettingsConfigDict(env_file='.env')

    # TELEGRAM
    tg_api_id: int
    tg_api_hash: str
    tg_bot_token: str | None = None
    tg_session_path: Path = PROJECT_ROOT / 'data' / 'bot.session'


settings = Settings()
