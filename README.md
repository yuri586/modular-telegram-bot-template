# Aiogram 3 Bot Template Platform
Production-oriented Telegram bot template built with **aiogram 3**.

The platform allows assembling different bots from the same codebase using:

- plugin modules
- demo profiles
- internal CMS
- shared infrastructure


Модульный шаблон Telegram-ботов на **aiogram 3** и **SQLAlchemy async**.

Проект задуман не как один конкретный бот, а как **платформа**, на которой можно собирать разные типы ботов из одного кода за счёт:

- общей инфраструктуры
- подключаемых плагинов
- демо-профилей
- CMS внутри Telegram

Сейчас основной рабочий сценарий платформы — **бот записи на услуги**.

---

## Что умеет проект

- `aiogram 3`
- `SQLAlchemy async`
- миграции через `Alembic`
- архитектура `core + plugins + profiles`
- Telegram CMS для контента
- демо-профили:
  - `photographer`
  - `psychologist`
  - `tutor`
- плагин записи (`booking`)
- админка слотов:
  - одиночное создание
  - массовое создание
  - генерация по диапазону и дням недели
  - копирование слотов с одного дня на другой

---

## Архитектура

Проект строится вокруг трёх основных слоёв.

### 1. Core

Инфраструктурный слой.

Сюда относятся:

- `app.py`
- `config.py`
- `database/`
- `middlewares/`
- `common/`

Core отвечает за:

- запуск приложения
- конфигурацию
- базу данных
- middleware
- общие helper-функции

### 2. Plugins

Плагины добавляют функциональность.

Текущие плагины:

- `booking`
- `shop`
- `groups`

Плагин может добавлять:

- routers
- команды
- кнопки в админке
- пользовательские сценарии

### 3. Profiles

Профили задают бизнес-сценарий и внешний вид демо-бота.

Текущие профили:

- `photographer`
- `psychologist`
- `tutor`

Профиль определяет:

- тексты
- UI labels
- demo content
- seed-данные

---

## Главная формула проекта

Бот собирается из двух компонентов:

- **Profile** — бизнес-контекст и контент
- **Plugins** — функциональные модули

Примеры:

### Photographer

```env
DEMO_PROFILE=photographer
ENABLE_BOOKING=1
```

### Psychologist

```env
DEMO_PROFILE=psychologist
ENABLE_BOOKING=1
```

### Tutor

```env
DEMO_PROFILE=tutor
ENABLE_BOOKING=1
```

## Требования

- Python 3.11 (целевая версия проекта и CI)
- `pip`
- SQLite для локальной разработки



## Быстрый старт

### 1. Создай виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Создай `.env`

Если в репозитории есть `.env.example`, можно взять его за основу:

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
ENABLE_SHOP=0
ENABLE_GROUPS=0

ADMIN_IDS=123456789
DEBUG_SQL=0
LOG_LEVEL=INFO
```

### 3. Примени миграции

```bash
alembic upgrade head
```

### 4. Проверь smoke-сборку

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

| Переменная | Назначение | Пример / значение |
| --- | --- | --- |
| `TOKEN` | Токен Telegram-бота | `123456:ABCDEF...` |
| `ENV` | Режим окружения | `dev` |
| `DB_URL` | URL базы данных SQLAlchemy | `sqlite+aiosqlite:///./db.sqlite3` |
| `DEMO_PROFILE` | Активный демо-профиль | `photographer` |
| `SEED_DEMO` | Заполнять БД демо-данными при старте | `0` или `1` |
| `ENABLE_BOOKING` | Включить плагин записи | `1` |
| `ENABLE_SHOP` | Включить плагин магазина | `0` |
| `ENABLE_GROUPS` | Включить плагин групп | `0` |
| `ADMIN_IDS` | Telegram ID админов через запятую | `123456789` |
| `DEBUG_SQL` | Включить SQL-лог | `0` |
| `LOG_LEVEL` | Уровень логирования | `INFO` |

## Демо-профили

Профиль выбирается через `DEMO_PROFILE`.

Поддерживаемые значения:

- `photographer`
- `psychologist`
- `tutor`

Если `SEED_DEMO=1`, при старте приложение заполняет БД демо-данными выбранного профиля.

### Быстрый запуск `photographer`

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=photographer DEBUG_SQL=0 python app.py
```

### Быстрый запуск `psychologist`

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=psychologist DEBUG_SQL=0 python app.py
```

### Быстрый запуск `tutor`

```bash
rm -f db.sqlite3
alembic upgrade head
SEED_DEMO=1 DEMO_PROFILE=tutor DEBUG_SQL=0 python app.py
```

## Миграции

Источник правды по схеме БД — Alembic.

Применить миграции:

```bash
alembic upgrade head
```

Если изменились модели:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Если видишь ошибку вроде `no such table`, сначала проверь, что миграции были применены.

## Плагины

Флаги включения плагинов:

```env
ENABLE_BOOKING=1
ENABLE_SHOP=0
ENABLE_GROUPS=0
```

Если `ENABLE_BOOKING=0`, сценарии записи и связанные кнопки не будут активны.

## Структура проекта

```text
app.py
config.py

common/
database/
docs/
filters/
handlers/
keyboards/
middlewares/
plugins/
profiles/
tests/
utils/
```

Ключевые директории:

- `plugins/` — функциональные модули
- `profiles/` — демо-профили
- `database/` — модели и ORM
- `handlers/` — базовые обработчики
- `docs/` — документация по проекту
- `tests/` — тесты

## Полезные команды

### Проверка кода

```bash
ruff check .
python -m compileall -q .
pytest -q
```

### Smoke-проверка

```bash
python app.py --smoke
```

### Показать таблицы SQLite

```bash
sqlite3 db.sqlite3 ".tables"
```

## Development

Документация по архитектуре и разработке: [docs/development.md](docs/development.md)

Базовый рабочий процесс:

```bash
git checkout template/base
git pull --ff-only
git checkout -b feature/my-feature
```

Стиль коммитов:

```text
feat(scope): new feature
fix(scope): bug fix
ux(scope): UI improvement
chore(scope): maintenance
docs: documentation update
```

## Цель проекта

Цель проекта — дать production-ready шаблон Telegram-ботов, на котором можно быстро собирать разные боты за счёт:

- общей платформы
- плагинов
- профилей
- переиспользуемой админки
