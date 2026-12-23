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
    google_redirect_uri: str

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

    @property
    def db_uri_checkpointer(self) -> str:
        return f'postgres://{self.postgres_user}:{self.postgres_password}@{self.db_host}:{self.db_port}/{self.postgres_db}?sslmode=disable'

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    # TELEGRAM
    tg_api_id: int
    tg_api_hash: str
    tg_bot_token: str | None = None
    tg_session_path: Path = PROJECT_ROOT / 'data' / 'bot.session'

    # AI
    ml_classifier_path: Path = PROJECT_ROOT / 'data' / 'ml_classifier.joblib'
    yandex_api_key: str = ''
    yandex_base_url: str = ''
    yandex_model: str = ''
    yandex_organization: str = ''


settings = Settings()
