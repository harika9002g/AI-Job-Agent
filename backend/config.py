from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gemini_api_key: str | None = None
    database_url: str = "sqlite:///./job_apply.db"

    class Config:
        env_file = ".env"


settings = Settings()
