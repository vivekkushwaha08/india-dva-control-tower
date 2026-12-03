from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "India DVA Control Tower API"
    database_url: str = "postgresql+psycopg://dva:dva@localhost:5432/dva_control_tower"
    api_prefix: str = "/api/v1"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
