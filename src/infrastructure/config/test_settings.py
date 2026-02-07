from pydantic_settings import BaseSettings, SettingsConfigDict


class TestSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env.test")

    database_url: str
    redis_url: str


def get_test_settings() -> TestSettings:
    return TestSettings()