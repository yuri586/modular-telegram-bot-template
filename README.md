# Telegram Bot Template

![Python](https://img.shields.io/badge/Python-3.11-blue)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-async-green)
![Alembic](https://img.shields.io/badge/Alembic-migrations-orange)
![SQLite](https://img.shields.io/badge/SQLite-dev-lightgrey)
![pytest](https://img.shields.io/badge/tests-pytest-brightgreen)
![Ruff](https://img.shields.io/badge/lint-Ruff-purple)
![CI](https://github.com/yuri586/telegram-bot-template/actions/workflows/ci.yml/badge.svg)

## О проекте

**Telegram Bot Template** — переиспользуемая платформенная основа для Telegram-ботов на Python.

Это не один готовый продукт, а инженерная база, на которой можно собирать разные продуктовые Telegram-боты: боты записи клиентов, боты для сбора заявок, контентные боты, Telegram CMS-сценарии и другие нишевые решения.

На базе этого шаблона отдельно развиваются продуктовые проекты:

* **Telegram Booking Bot** — бот записи клиентов на услуги
* **Telegram Lead Bot** — бот для сбора и первичной обработки заявок

Проект демонстрирует:

* архитектуру с `plugin registry`
* асинхронную ORM на SQLAlchemy
* миграции через Alembic
* Telegram CMS
* demo profiles
* подключаемые функциональные модули
* тесты для ключевых частей шаблона

Главная идея:

```text
bot = demo profile + enabled plugins
```

Профиль задаёт контент, тексты и UI-лейблы.
Плагины добавляют функциональные сценарии: запись, заявки, админский каталог, обработку групп.

## Моя роль

Проект разработан в формате **AI-assisted development**.

Я отвечал за постановку задачи, выделение общей архитектуры Telegram-бота, проверку plugin-based структуры, запуск demo profiles, проверку миграций, тестов, Telegram CMS, optional booking/lead modules и доведение шаблона до состояния переиспользуемой базы.

Код создавался с активным использованием AI-инструментов. При этом я проверял результат вручную: запускал проект, анализировал ошибки и логи, проверял сценарии, исправлял проблемы, прогонял тесты и контролировал итоговое поведение шаблона.

---

## Что можно собрать на базе шаблона

На базе этого шаблона можно создавать:

* бота записи клиентов на услуги
* бота для специалиста или консультанта
* lead capture bot для сбора заявок
* content/showcase bot с разделами и карточками
* Telegram-бота с управляемым контентом через CMS
* простой админский каталог товаров
* lightweight moderation bot для групп
* отдельный продуктовый Telegram-бот со своей бизнес-логикой поверх общей базы

---

## Скриншоты

Скриншоты показывают демо-профиль и работу базовой архитектуры: пользовательское меню, Telegram-админку и optional booking plugin.

### Главное меню demo profile

![Главное меню demo profile](docs/assets/screenshots/main-menu.png)

### Telegram admin panel

![Telegram admin panel](docs/assets/screenshots/admin-panel.png)

### Optional booking plugin

![Optional booking plugin](docs/assets/screenshots/booking-services.png)

---

## Стек и требования

* Python 3.11
* aiogram 3
* SQLAlchemy async
* Alembic
* SQLite для локальной разработки
* pytest
* Ruff
* Telegram Bot API
* Telegram bot token для запуска

---

## Что входит в шаблон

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
Продуктовые проекты могут по-разному использовать и показывать этот контент.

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

---

## Подключаемые плагины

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

Важно: в этом репозитории `booking` — это reusable booking capability внутри базового шаблона.
Готовый продуктовый booking-сценарий публикуется отдельно как **Telegram Booking Bot**.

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
Более законченный lead-продукт публикуется отдельно как **Telegram Lead Bot**.

### `shop`

Optional plugin для админского CRUD товаров.

Включает:

* создание товара администратором
* просмотр списка товаров
* редактирование товара
* удаление товара

Важно: это не полноценный e-commerce bot.
В этом шаблоне нет полноценной пользовательской корзины, оформления заказа и оплаты.

### `groups`

Optional plugin с простым примером group/supergroup handler.

Включает:

* router для групп
* простой moderation-oriented message handling example

Важно: это не полноценный продукт для управления группами.

---

## Что этот репозиторий не обещает

Этот шаблон не стоит воспринимать как:

* полноценный booking-продукт
* полноценную lead CRM
* готовый showcase product
* e-commerce bot
* универсальный framework для любого Telegram-бота
* гарантию production-ready решения для всех сценариев

Это практичная переиспользуемая основа с тестами, миграциями, Telegram CMS, demo profiles и optional plugins.

---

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

Важно: Alembic читает `DB_URL` из переменных окружения. Файл `.env` при запуске Alembic не загружается автоматически; для нестандартной базы передавайте `DB_URL=...` прямо в команде.

### 4. Проверить smoke-сборку

```bash
DEMO_PROFILE=photographer \
SEED_DEMO=0 \
ENABLE_BOOKING=0 \
ENABLE_LEADS=0 \
ENABLE_SHOP=0 \
ENABLE_GROUPS=0 \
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

---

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

---

## Demo data note

Все профили, контакты, тексты и бизнес-сценарии в этом репозитории являются демо-данными.

Они нужны для демонстрации архитектуры, проверки сценариев и локальной разработки.
Они не являются реальными клиентскими данными или готовыми production-проектами.

---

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

---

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

---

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

---

## Проверки

Рекомендуемый порядок проверок:

```bash
python -m compileall -q .
ruff check .
python -m pytest -q

DEMO_PROFILE=photographer \
SEED_DEMO=0 \
ENABLE_BOOKING=0 \
ENABLE_LEADS=0 \
ENABLE_SHOP=0 \
ENABLE_GROUPS=0 \
python app.py --smoke
```

---

## Workflow разработки

Для работы над изменениями:

```bash
git checkout main
git pull --ff-only
git checkout -b feature/my-feature
```

Рекомендуемый подход:

* изменения общей инфраструктуры держать отдельно от продуктовой логики
* новые продуктовые сценарии лучше выносить в отдельные репозитории или отдельные ветки разработки
* не смешивать в одном изменении core-архитектуру, demo content и product-specific behavior без явной причины

---

## Стиль коммитов

Примеры:

```text
feat(scope): add new feature
fix(scope): fix bug
ux(scope): improve user experience
chore(scope): maintenance
docs(scope): update documentation
```

---

## Цель проекта

Цель этого репозитория — дать переиспользуемую основу для Telegram-ботов:

* с общей инфраструктурой
* с Telegram CMS
* с demo profiles
* с optional plugins
* с миграциями
* с тестами
* с возможностью создавать отдельные продуктовые решения поверх общей базы

Этот репозиторий отвечает не на вопрос “какой это готовый бот?”, а на вопрос:

```text
какую основу я получаю и что из неё можно собрать?
```



## Product demos built from this template

- [Telegram Booking Bot](https://github.com/yuri586/telegram-booking-bot) — standalone appointment booking product built from this base template.
- [Telegram Lead Bot](https://github.com/yuri586/telegram-lead-bot) — standalone lead capture / client request product built from this base template.

