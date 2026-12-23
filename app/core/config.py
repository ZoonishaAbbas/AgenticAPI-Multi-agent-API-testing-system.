from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "API Testing Agent"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite+aiosqlite:///./api_testing_agent.db"

    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"

    # API testing security
    ALLOW_LOCAL_TESTING: bool = False
    LOCAL_TEST_ALLOWED_HOSTS: str = "localhost,127.0.0.1,::1"
    REQUEST_TIMEOUT: float = 10.0
    MAX_RESPONSE_SIZE: int = 1_000_000
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()