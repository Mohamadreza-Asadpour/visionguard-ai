from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "VisionGuard API"
    app_version: str = "1.0.0"
    debug: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()