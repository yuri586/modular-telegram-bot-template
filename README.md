# Aiogram 3 Bot Template (core + plugins) — v1

Универсальный шаблон Telegram-бота на **aiogram 3** с архитектурой **core + plugins** и демо-профилями (**profiles/**).
Схема БД — **только Alembic** (runtime не создаёт таблицы).

---

## Быстрый старт (локально)

### 1) Установка
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

2) .env (минимум)
TOKEN=123456:ABCDEF...

ENV=dev
DB_URL=sqlite+aiosqlite:///./db.sqlite3

# демо-профиль (контент)
DEMO_PROFILE=photographer
SEED_DEMO=1

# отладка
DEBUG=1
DEBUG_SQL=0
LOG_LEVEL=INFO

# плагины
ENABLE_BOOKING=1
ENABLE_PLUGIN_SHOP=0
ENABLE_PLUGIN_GROUPS=0


3) Применить миграции (ОБЯЗАТЕЛЬНО)
alembic upgrade head
4) Запуск
python app.py
Демо-профили (переключение ниши без изменения логики)

Профиль меняется переменной окружения DEMO_PROFILE.
Seed выполняется только при SEED_DEMO=1.

Доступные профили v1:

photographer — демо “фотограф”

psychologist — демо “психолог Ирина”

tutor — демо “репетитор английского”

Готовые команды демо (быстро показать клиенту)

Важно: python app.py не завершается (polling). Команды ниже запускают бота и он будет работать, пока ты не остановишь Ctrl+C.

Фотограф
rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=photographer DEBUG_SQL=0 python app.py
Психолог (Ирина)
rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=psychologist DEBUG_SQL=0 python app.py
Репетитор английского
rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=tutor DEBUG_SQL=0 python app.py
Reset SQLite (с нуля)

Runtime не удаляет БД сам. Если нужно начать с чистой базы:

rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=<profile> python app.py
Миграции (правило №1)

Не используем Base.metadata.create_all() в runtime.

Всегда:

alembic upgrade head

Если изменил модели — создаёшь миграцию:

alembic revision --autogenerate -m "describe change"
alembic upgrade head
Плагины

Флаги включения:

ENABLE_BOOKING=1
ENABLE_PLUGIN_SHOP=0
ENABLE_PLUGIN_GROUPS=0

Важно: если ENABLE_BOOKING=0, кнопки “Записаться/Мои записи” на главной не показываются.

Структура профилей (demo)

profiles/<name>/content.py — данные демо (баннеры/разделы/услуги/слоты)

profiles/<name>/seed.py — сид профиля (вызывает общий seed-движок)

profiles/registry.py — выбор профиля по DEMO_PROFILE

Шпаргалка

Показать таблицы:

sqlite3 db.sqlite3 ".tables"

Если видишь no such table: ... — значит не применил миграции:

alembic upgrade head

Отключить простыню SQL:

DEBUG_SQL=0

Логи:

LOG_LEVEL=INFO
CI

GitHub Actions:

ruff check tests

alembic upgrade head

pytest -q


### После вставки — зафиксируй коммит
```bash
git add README.md
git commit -m "docs(readme): add demo commands and profiles"