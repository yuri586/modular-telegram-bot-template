


# Aiogram 3 Bot Template

Шаблон Telegram-бота на `aiogram 3` с архитектурой `core + plugins`, демо-профилями из `profiles/` и миграциями через Alembic.

Основной принцип проекта: схема БД управляется миграциями. Во время запуска приложение не создаёт таблицы автоматически для основной схемы.

## Что есть в проекте

- `aiogram 3`
- архитектура `core + plugins`
- демо-профили `photographer`, `psychologist`, `tutor`
- Alembic для миграций
- SQLite по умолчанию для локальной разработки

## Требования

- Python `3.11`
- `pip`
- SQLite для локальной разработки

## Быстрый старт

### 1. Создай виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Создай `.env`

```bash
cp .env.example .env
```

Минимальный набор переменных:

```env
TOKEN=123456:ABCDEF...
ENV=dev
DB_URL=sqlite+aiosqlite:///./db.sqlite3
DEMO_PROFILE=photographer
SEED_DEMO=1
ENABLE_BOOKING=1
ADMIN_IDS=123456789
LOG_LEVEL=INFO
```

Полный список смотри в `.env.example`.

### 3. Примени миграции

```bash
alembic upgrade head
```

### 4. Проверь сборку проекта

```bash
python app.py --smoke
```

Ожидаемый результат:

```text
SMOKE OK
```

### 5. Запусти бота

```bash
python app.py
```

## Переменные окружения

| Переменная | Описание | Значение По умолчанию / пример |
| --- | --- | --- |
| `TOKEN` | Токен Telegram-бота. Обязательная переменная. | нет |
| `ENV` | Режим окружения: `dev` или `prod`. | `dev` |
| `DB_URL` | SQLAlchemy URL базы данных. | `sqlite+aiosqlite:///./db.sqlite3` |
| `DEMO_PROFILE` | Активный демо-профиль. | `photographer` |
| `SEED_DEMO` | Заполнять БД демо-данными при старте. | `0` или `1` |
| `ENABLE_BOOKING` | Включить плагин записи. | `1` в `.env.example` |
| `ENABLE_SHOP` | Включить плагин магазина. | `0` |
| `ENABLE_GROUPS` | Включить плагин групп. | `0` |
| `ADMIN_IDS` | Список ID админов через запятую. | пусто |
| `DEBUG_SQL` | Включить SQL-лог SQLAlchemy. | `0` |
| `LOG_LEVEL` | Уровень логирования. | `INFO` |

Для обратной совместимости также поддерживаются `ENABLE_PLUGIN_SHOP` и `ENABLE_PLUGIN_GROUPS`.

## Демо-профили

Профиль выбирается через `DEMO_PROFILE`.

Доступные значения:

- `photographer`
- `psychologist`
- `tutor`

Если `SEED_DEMO=1`, при старте приложения выполняется заполнение БД данными выбранного профиля.

### Быстрый запуск демо-профиля

#### Photographer

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=photographer DEBUG_SQL=0 python app.py
```

#### Psychologist

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=psychologist DEBUG_SQL=0 python app.py
```

#### Tutor

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=tutor DEBUG_SQL=0 python app.py
```

## Миграции

Основной источник правды по схеме БД: Alembic.

Применить все миграции:

```bash
alembic upgrade head
```

Если изменились модели:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Если видишь ошибку `no such table`, сначала проверь, что миграции были применены.

## Плагины

Флаги включения:

- `ENABLE_BOOKING=1`
- `ENABLE_SHOP=0`
- `ENABLE_GROUPS=0`

Если `ENABLE_BOOKING=0`, кнопки записи на главной не отображаются.

## Полезные команды

Показать таблицы SQLite:

```bash
sqlite3 db.sqlite3 ".tables"
```

Запустить smoke-проверку:

```bash
python app.py --smoke
```

Отключить SQL-лог:

```env
DEBUG_SQL=0
```

Установить уровень логов:

```env
LOG_LEVEL=INFO
```

## Проверки

Команды, которые используются в проекте и CI:

```bash
ruff check .
alembic upgrade head
python -m compileall -q .
pytest -q
```
