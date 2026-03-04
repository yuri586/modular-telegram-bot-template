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

    ADMIN_IDS: set[int] = parse_admin_ids(os.getenv("ADMIN_IDS", ""))

    ENABLE_GROUPS: bool = os.getenv("ENABLE_GROUPS", "0") == "1"

    # 🔌 Плагины
    ENABLE_DEBUG_MW: bool = os.getenv("ENABLE_DEBUG_MW", "0") == "1"
    ENABLE_PLUGIN_SHOP: bool = os.getenv("ENABLE_PLUGIN_SHOP", "0") == "1"
    ENABLE_PLUGIN_GROUPS: bool = os.getenv("ENABLE_GROUPS", "0") == "1"
    
    ENABLE_BOOKING: bool = os.getenv("ENABLE_BOOKING", "0") == "1"

    ENV: str = os.getenv("ENV", "dev")          # dev / prod
    DEMO_PROFILE: str = os.getenv("DEMO_PROFILE", "photographer")
    SEED_DEMO: bool = os.getenv("SEED_DEMO", "0") == "1"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    DB_SCHEMA_HELPERS: bool = os.getenv("DB_SCHEMA_HELPERS", "0") == "1"  # для ensure_schema_compat, только dev
    


settings = Settings()
