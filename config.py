import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing")
    return value


class Settings:
    TOKEN: str = get_required_env("TOKEN")
    DEBUG: bool = os.getenv("DEBUG", "0") == "1"
    ALLOWED_UPDATES = ("message", "edited_message")


settings = Settings()
