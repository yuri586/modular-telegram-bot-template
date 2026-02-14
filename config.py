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

    DEBUG_INCOMING: bool = os.getenv("DEBUG_INCOMING", "1") == "1"
    DEBUG_UPDATES_FULL: bool = os.getenv("DEBUG_UPDATES_FULL", "0") == "1"
    DEBUG_OUTGOING: bool = os.getenv("DEBUG_OUTGOING", "0") == "1"

    ALLOWED_UPDATES = ("message", "edited_message", "callback_query")



settings = Settings()
