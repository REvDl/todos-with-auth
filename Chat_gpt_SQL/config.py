import os
from pydantic_settings import SettingsConfigDict, BaseSettings

class Settings(BaseSettings):
    SECRET_KEY:str
    ALGORITHM:str
    DUMMY_HASH:str
    DUMMY_PASSWORD:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int
    DATABASE_URL:str

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), ".env")  # путь относительно config.py
    )

settings = Settings()

