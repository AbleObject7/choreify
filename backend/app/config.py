from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Choreify Backend"
    database_url: str = "sqlite:///./choreify.db"
    trial_days: int = 14
    subscription_price_usd: int = 17

    model_config = SettingsConfigDict(env_file=".env", env_prefix="CHOREIFY_")


settings = Settings()
