
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "KAREN"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"

    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"

    # Model context configuration
    OLLAMA_NUM_CTX: int = 8192
    OLLAMA_NUM_PREDICT: int = 1024

    # Context budget configuration
    CONTEXT_MAX_MESSAGES: int = 20
    CONTEXT_RESPONSE_RESERVE: int = 1024

    DATABASE_URL: str = "sqlite+aiosqlite:///./karen.db"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
