# Aiogram 3 Bot Template (core + plugins) — v1

Универсальный шаблон Telegram-бота на **aiogram 3** с архитектурой **core + plugins** и **demo-профилями** (контент/seed отдельно от логики).

## Что важно про архитектуру

- **Core** — общая логика (роутеры, модели, CMS, клавиатуры, утилиты).
- **Plugins** — фичи, включаемые флагами (booking, shop, groups).
- **Profiles** — demo-контент (баннеры/разделы/карточки/услуги/слоты), переключаются через `DEMO_PROFILE`.
- **DB schema** — источник истины: **Alembic** (runtime не создаёт таблицы).

---

## Быстрый старт (локально)

### 1) Установка
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

TOKEN=123456:ABCDEF...


2) .env (минимальный пример)
ENV=dev
DB_URL=sqlite+aiosqlite:///./db.sqlite3

# demo profile (витрина)
DEMO_PROFILE=photographer
SEED_DEMO=1

# debug
DEBUG=1
DEBUG_SQL=0
LOG_LEVEL=INFO

# plugins
ENABLE_BOOKING=1
ENABLE_PLUGIN_SHOP=0
ENABLE_PLUGIN_GROUPS=0

3) Создать/обновить схему БД (ОБЯЗАТЕЛЬНО)

Схема создаётся/обновляется только миграциями:

alembic upgrade head
4) Запустить с демо-контентом (seed)

Seed выполняется только если SEED_DEMO=1:

SEED_DEMO=1 DEMO_PROFILE=photographer python app.py

Обычно удобно одной строкой:

alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=photographer python app.py
Демо-профили (показ разных ниш)

Доступные профили:

photographer

psychologist (Ирина)

Переключение:

DEMO_PROFILE=psychologist SEED_DEMO=1 python app.py
DEMO_PROFILE=photographer SEED_DEMO=1 python app.py
Важно про данные и профили

Профиль — это контент, а база — общая.
Если ты переключаешь DEMO_PROFILE без сброса БД, то:

записи/пользователи/бронь остаются в той же базе

и “Мои записи” покажет то, что уже было создано ранее

Для “чистого демо” под конкретную нишу — делай reset SQLite (см. ниже).

Reset SQLite (полный сброс локальной БД)

Runtime не делает RESET_DB автоматически.

Если нужно “с нуля” (чистое демо под нишу):

rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=psychologist python app.py
Миграции (правило №1)

Не используем Base.metadata.create_all() в runtime.

Всегда применяем:

alembic upgrade head

Если поменял модели — создаёшь миграцию:

alembic revision --autogenerate -m "describe change"
alembic upgrade head
Логи и ошибки (v1)

Логи включаются через LOG_LEVEL (по умолчанию INFO)

SQL-лог управляется DEBUG_SQL (лучше держать 0)

Если произошла ошибка в обработчике:

она логируется (stacktrace)

пользователю приходит короткое сообщение “попробуйте позже”

Плагины (включение через .env)
ENABLE_BOOKING=1
ENABLE_PLUGIN_SHOP=0
ENABLE_PLUGIN_GROUPS=0
UI-важное

Кнопки записи на главном меню показываются только если ENABLE_BOOKING=1.

Структура профилей (demo)

profiles/<name>/content.py — данные демо (баннеры/разделы/карточки/услуги/слоты)

profiles/<name>/seed.py — сид профиля (через общий seed-движок)

profiles/<name>/profile.py — объект профиля (slug + seed)

profiles/registry.py — выбор профиля по DEMO_PROFILE

CI (GitHub Actions)

Пайплайн:

ruff check tests

alembic upgrade head

pytest -q

Цель: всегда зелёный.

Частые проблемы
1) no such table: banners / ... sections ...

Ты забыл миграции:

alembic upgrade head
2) “простыня SQL”

Выключи:

DEBUG_SQL=0
3) Профили “мешают” записи друг другу

Это одна база.
Для чистого демо — делай reset:

rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=psychologist python app.py
Шпаргалка команд

Создать/обновить схему:

alembic upgrade head

Чистое демо профиля:

rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=photographer python app.py
rm -f db.sqlite3 && alembic upgrade head && SEED_DEMO=1 DEMO_PROFILE=psychologist python app.py

Проверить таблицы:

sqlite3 db.sqlite3 ".tables"