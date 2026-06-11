# Aiogram 3 Telegram Bot Base Template

Переиспользуемая базовая ветка для создания Telegram-ботов на **aiogram 3**, **SQLAlchemy async**, **Alembic**, с Telegram CMS, демо-профилями и optional plugins.

Этот репозиторий представляет ветку `template/base`.

Это не готовый booking-продукт, не полноценная lead CRM и не отдельный showcase-продукт.
Это общая основа проекта, от которой могут развиваться более узкие продуктовые ветки, например:

* `product/booking`
* `product/lead`
* `product/showcase`

## Что это за репозиторий

`template/base` — это reusable base/template branch.

Она содержит общую инфраструктуру Telegram-бота:

* запуск приложения
* конфигурацию через переменные окружения
* асинхронную работу с базой данных
* миграции Alembic
* Telegram CMS для управления контентом
* plugin registry
* демо-профили
* optional plugins

Главная идея проекта:

```text
бот = demo profile + enabled plugins
```

Профиль задаёт демо-контент, тексты и UI-лейблы.
Плагины добавляют функциональные сценарии.

## Что входит в `template/base`

### Core

Базовая инфраструктура проекта:

* `app.py` — запуск бота, подключение роутеров, smoke-check, seed demo data
* `config.py` — чтение настроек из окружения и startup preflight checks
* `common/` — общие helper-функции, команды, логи, UI labels, работа со временем
* `middlewares/` — middleware для DB-сессий и отладки
* `handlers/` — базовые user/admin/menu/CMS handlers
* `database/` — модели SQLAlchemy, ORM-функции, engine, seed utilities
* `alembic/` — миграции базы данных

### Telegram CMS

В проекте есть CMS внутри Telegram-админки.

Она позволяет управлять контентом бота:

* banners / pages
* sections
* content items
* видимостью элементов
* сортировкой
* текстами
* фото и описаниями, где это поддерживается handlers

CMS является общей инфраструктурой.
Продуктовые ветки могут по-разному использовать и показывать этот контент.

### Demo profiles

Демо-профили находятся в `profiles/`.

Поддерживаются профили:

* `photographer`
* `psychologist`
* `tutor`

Профиль может задавать:

* slug профиля
* тексты
* UI labels
* demo banners
* demo sections
* demo content items
* demo services
* demo time slots для booking plugin

Эти профили нужны для локальной разработки, проверки и демонстрации архитектуры.
Они не являются отдельными production-продуктами.

## Optional plugins

Плагины находятся в `plugins/` и подключаются через переменные окружения.

### `booking`

Optional plugin для записи на услуги.

Включает:

* пользовательский сценарий записи
* выбор услуги
* выбор свободного слота
* создание записи
* отмену записи
* список записей пользователя
* админское управление услугами
* админское управление слотами
* список записей в админке
* изменение статусов записей
* bulk slot helpers

Важно: в `template/base` это reusable booking capability.
Не стоит описывать эту ветку как полноценный booking-продукт.

### `leads`

Optional plugin для простой заявки / lead form.

Включает:

* пользовательский сценарий заявки
* выбор типа запроса
* ввод имени
* ввод контакта
* ввод описания
* сохранение заявки в `lead_requests`
* ORM helpers для пагинации и статусов

Важно: это не полноценная CRM.
Для более законченного lead-продукта должна использоваться отдельная продуктовая ветка.

### `shop`

Optional plugin для админского CRUD товаров.

Включает:

* создание товара администратором
* просмотр списка товаров
* редактирование товара
* удаление товара

Важно: это не полноценный e-commerce bot.
В `template/base` нет полноценной пользовательской корзины, оформления заказа и оплаты.

### `groups`

Optional plugin с простым примером group/supergroup handler.

Включает:

* router для групп
* простой moderation-oriented message handling example

Важно: это не полноценный продукт для управления группами.

## Что можно собрать на базе этой ветки

`template/base` можно использовать как основу для разных Telegram-ботов:

* бот записи на услуги
* бот специалиста или консультанта
* бот с управляемым контентом через Telegram CMS
* showcase/content bot с разделами и карточками
* простой lead capture bot
* бот с админским каталогом товаров
* lightweight group moderation bot
* продуктовая ветка с собственной бизнес-логикой поверх общей базы

Правильная модель развития:

```text
template/base       -> общая инфраструктура
product/booking     -> booking-продукт
product/lead        -> lead-продукт
product/showcase    -> showcase/content-продукт
```

## Что этот репозиторий не обещает

`template/base` не стоит воспринимать как:

* полноценный booking-продукт
* полноценную lead CRM
* готовый showcase product
* e-commerce bot
* универсальный framework для любого Telegram-бота
* гарантию production-ready решения для всех сценариев

Это практичная переиспользуемая основа с тестами, миграциями, Telegram CMS, demo profiles и optional plugins.

## Требования

* Python 3.11
* `pip`
* SQLite для локальной разработки
* Telegram bot token

## Быстрый старт

### 1. Создать виртуальное окружение

```bash
python -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Создать `.env`

```bash
cp .env.example .env
```

Минимально нужно указать:

```env
TOKEN=123456:ABCDEF...
ADMIN_IDS=123456789
```

`TOKEN` нужен для запуска Telegram-бота.

Если включён `ENABLE_BOOKING=1`, то `ADMIN_IDS` также нужен для startup preflight checks.

Пример `.env` для demo booking profile:

```env
TOKEN=123456:ABCDEF...
ENV=dev
DB_URL=sqlite+aiosqlite:///./db.sqlite3

ADMIN_IDS=123456789

DEMO_PROFILE=photographer
SEED_DEMO=1

ENABLE_BOOKING=1
ENABLE_LEADS=0
ENABLE_SHOP=0
ENABLE_GROUPS=0

BOOKING_TIMEZONE=UTC

DEBUG=0
DEBUG_SQL=0
LOG_LEVEL=INFO
```

Для минимального запуска без optional plugins:

```env
ENABLE_BOOKING=0
ENABLE_LEADS=0
ENABLE_SHOP=0
ENABLE_GROUPS=0
```

### 3. Применить миграции

```bash
python -m alembic upgrade head
```

### 4. Проверить smoke-сборку

```bash
python app.py --smoke
```

Ожидаемый результат:

```text
SMOKE OK
```

### 5. Запустить бота

```bash
python app.py
```

## Demo data

Демо-данные управляются переменными:

```env
DEMO_PROFILE=photographer
SEED_DEMO=1
```

Поддерживаемые значения `DEMO_PROFILE`:

```text
photographer
psychologist
tutor
```

При `SEED_DEMO=1` приложение при запуске загружает demo data выбранного профиля.

Важные правила:

* demo seeding рассчитан на пустую базу
* один профиль лучше запускать на одной базе
* чтобы попробовать другой профиль, используй свежую БД или новый `DB_URL`
* после первого seed-запуска лучше поставить `SEED_DEMO=0`

Пример первого запуска профиля `photographer`:

```bash
SEED_DEMO=1 DEMO_PROFILE=photographer python app.py
```

После первичного заполнения:

```bash
SEED_DEMO=0 DEMO_PROFILE=photographer python app.py
```

## Demo data note

Все профили, контакты, тексты и бизнес-сценарии в этой ветке являются демо-данными.

Они нужны для демонстрации архитектуры, проверки сценариев и локальной разработки.
Они не являются реальными клиентскими данными или готовыми production-проектами.

## Переменные окружения

| Переменная           | Назначение                         | Пример / значение                  |
| -------------------- | ---------------------------------- | ---------------------------------- |
| `TOKEN`              | Токен Telegram-бота                | `123456:ABCDEF...`                 |
| `ENV`                | Окружение                          | `dev`, `prod`                      |
| `DB_URL`             | URL базы данных SQLAlchemy         | `sqlite+aiosqlite:///./db.sqlite3` |
| `ADMIN_IDS`          | Telegram ID админов через запятую  | `123456789`                        |
| `DEMO_PROFILE`       | Активный demo profile              | `photographer`                     |
| `SEED_DEMO`          | Заполнять БД demo data при старте  | `0` или `1`                        |
| `ENABLE_BOOKING`     | Включить booking plugin            | `0` или `1`                        |
| `ENABLE_LEADS`       | Включить leads plugin              | `0` или `1`                        |
| `ENABLE_SHOP`        | Включить shop admin CRUD plugin    | `0` или `1`                        |
| `ENABLE_GROUPS`      | Включить groups plugin             | `0` или `1`                        |
| `BOOKING_TIMEZONE`   | Timezone для booking business time | `UTC`                              |
| `DEBUG`              | Включить debug mode                | `0` или `1`                        |
| `DEBUG_INCOMING`     | Логировать входящие bot calls      | `0` или `1`                        |
| `DEBUG_UPDATES_FULL` | Логировать полный payload updates  | `0` или `1`                        |
| `DEBUG_OUTGOING`     | Логировать исходящие bot calls     | `0` или `1`                        |
| `DEBUG_SQL`          | Включить SQL echo/logging          | `0` или `1`                        |
| `ENABLE_DEBUG_MW`    | Включить debug middleware          | `0` или `1`                        |
| `RESET_DB`           | Локальный reset flag               | `0` или `1`                        |
| `LOG_LEVEL`          | Уровень логирования                | `INFO`                             |

Также могут поддерживаться backward-compatible aliases:

```env
ENABLE_PLUGIN_SHOP=0
ENABLE_PLUGIN_GROUPS=0
```

Предпочтительные имена:

```env
ENABLE_SHOP=0
ENABLE_GROUPS=0
```

## Миграции

Источник правды по схеме базы данных — Alembic.

Применить миграции:

```bash
python -m alembic upgrade head
```

Создать новую миграцию после изменения моделей:

```bash
python -m alembic revision --autogenerate -m "describe change"
python -m alembic upgrade head
```

Если появилась ошибка вроде `no such table`, сначала проверь, что миграции были применены.

Текущая схема включает:

* core CMS/content tables
* users
* products
* services
* bookings
* time slots
* lead requests

## Структура проекта

```text
app.py
config.py
alembic/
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

* `common/` — общие helpers, capabilities, commands, logging, UI helpers
* `database/` — модели SQLAlchemy, ORM helpers, engine, seed utilities
* `handlers/` — базовые user/admin/CMS/menu handlers
* `plugins/` — optional modules, подключаемые через plugin registry
* `profiles/` — demo profile contracts, registry, content, seed data, UI labels
* `alembic/` — миграции базы данных
* `tests/` — тесты core-поведения и optional plugins
* `docs/` — дополнительная документация

## Проверки

Рекомендуемый порядок проверок:

```bash
python -m compileall -q .
ruff check .
python -m pytest -q
python app.py --smoke
```

## Workflow разработки

Для работы над reusable base:

```bash
git checkout template/base
git pull --ff-only
git checkout -b feature/my-feature
```

Правило веток:

* reusable platform/core изменения — в `template/base`
* booking product behavior — в `product/booking`
* lead product behavior — в `product/lead`
* showcase/content product behavior — в `product/showcase`

Не стоит смешивать product-specific behavior с base-веткой без явной причины.

## Стиль коммитов

Примеры:

```text
feat(scope): add new feature
fix(scope): fix bug
ux(scope): improve user experience
chore(scope): maintenance
docs(scope): update documentation
```

## Цель ветки

Цель `template/base` — дать переиспользуемую основу для Telegram-ботов:

* с общей инфраструктурой
* с Telegram CMS
* с demo profiles
* с optional plugins
* с миграциями
* с тестами
* с возможностью создавать отдельные product branches поверх общей базы

Эта ветка отвечает не на вопрос “какой это готовый бот?”, а на вопрос:

```text
какую основу я получаю и что из неё можно собрать?
```
