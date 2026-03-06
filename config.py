import os

from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())


def get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing")
    return value


def parse_admin_ids(value: str) -> set[int]:
    # ADMIN_IDS="123,456,789"
    return {int(x) for x in value.split(",") if x.strip().isdigit()}

def env_bool(name: str, default: str = "0") -> bool:
    return os.getenv(name, default).strip() == "1"


class Settings:
    TOKEN: str = get_required_env("TOKEN")

    DEBUG: bool = env_bool("DEBUG", "0")

    DEBUG_INCOMING: bool = env_bool("DEBUG_INCOMING", "1")
    DEBUG_UPDATES_FULL: bool = env_bool("DEBUG_UPDATES_FULL", "0")
    DEBUG_OUTGOING: bool = env_bool("DEBUG_OUTGOING", "0")

    DEBUG_SQL: bool = env_bool("DEBUG_SQL", "0")

    RESET_DB: bool = env_bool("RESET_DB", "0")
    DB_URL: str = os.getenv("DB_URL", "sqlite+aiosqlite:///./db.sqlite3")
    DB_ECHO: bool = DEBUG_SQL

    ADMIN_IDS: set[int] = parse_admin_ids(os.getenv("ADMIN_IDS", ""))

    
    # PLUGINS / FLAGS (normalized)
    # ----------------------------
    # Debug middleware включаем только в DEBUG=1, чтобы не “шуметь” в prod
    ENABLE_DEBUG_MW: bool = DEBUG and env_bool("ENABLE_DEBUG_MW", "0")

    # Нормальные имена флагов
    ENABLE_GROUPS: bool = env_bool("ENABLE_GROUPS", "0") or env_bool("ENABLE_PLUGIN_GROUPS", "0")
    ENABLE_SHOP: bool = env_bool("ENABLE_SHOP", "0") or env_bool("ENABLE_PLUGIN_SHOP", "0")
    ENABLE_BOOKING: bool = env_bool("ENABLE_BOOKING", "0")

    # 🔌 Плагины
    # временная обратная совместимость (можно выпилить позже)
    # ----------------------------
    ENABLE_PLUGIN_SHOP: bool = ENABLE_SHOP
    ENABLE_PLUGIN_GROUPS: bool = ENABLE_GROUPS
    

    ENV: str = os.getenv("ENV", "dev")          # dev / prod
    DEMO_PROFILE: str = os.getenv("DEMO_PROFILE", "photographer")
    SEED_DEMO: bool = env_bool("SEED_DEMO", "0")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    DB_SCHEMA_HELPERS: bool = env_bool("DB_SCHEMA_HELPERS", "0")  # для ensure_schema_compat, только dev
    


settings = Settings()
