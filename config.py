import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing")
    return value


def parse_admin_ids(value: str) -> set[int]:
    # ADMIN_IDS="123,456,789"
    return {int(x) for x in value.split(",") if x.strip().isdigit()}


class Settings:
    TOKEN: str = get_required_env("TOKEN")

    DEBUG: bool = os.getenv("DEBUG", "0") == "1"

    DEBUG_INCOMING: bool = os.getenv("DEBUG_INCOMING", "1") == "1"
    DEBUG_UPDATES_FULL: bool = os.getenv("DEBUG_UPDATES_FULL", "0") == "1"
    DEBUG_OUTGOING: bool = os.getenv("DEBUG_OUTGOING", "0") == "1"

    DEBUG_SQL: bool = os.getenv("DEBUG_SQL", "0") == "1"

    RESET_DB: bool = os.getenv("RESET_DB", "0") == "1"
    DB_URL: str = os.getenv("DB_URL", "sqlite+aiosqlite:///./db.sqlite3")
    DB_ECHO: bool = DEBUG_SQL

    #ALLOWED_UPDATES = ("message", "edited_message", "callback_query")
    ADMIN_IDS: set[int] = parse_admin_ids(os.getenv("ADMIN_IDS", ""))


settings = Settings()
