# Development Guide

Этот проект — не один Telegram-бот.

Это **Telegram Bot Template Platform**: единая кодовая база, на которой можно собирать разные боты с помощью **profiles** и **plugins**.

---

## Ментальная модель

Проект состоит из четырёх основных слоёв:

- `core` → инфраструктура
- `plugins` → функциональные возможности
- `profiles` → бизнес-сценарий и UI
- `cms` → редактируемый контент

Главная формула проекта:

```text
bot = profile + enabled plugins
1. Core

Слой core отвечает только за инфраструктуру.

Основные части:

app.py
config.py
database/
middlewares/
common/

Что делает core:

запуск приложения

загрузка конфигурации

работа с БД

middleware

общие helper-функции

Важно:

core не должен зависеть от конкретных плагинов

core даёт платформу, а не бизнес-логику отдельного бота

2. Plugins

Плагины — это отдельные функциональные модули.

Расположены в:

plugins/

Примеры:

plugins/booking
plugins/shop
plugins/groups

В будущем сюда могут добавляться:

gallery
leads
writer

Каждый plugin может добавлять:

routers

commands

кнопки админки

пункты пользовательского меню

модели / ORM-логику

миграции и seed-логику

Идея:

новые возможности добавляются как plugins

ядро не переписывается под каждый новый тип бота

3. Profiles

Profiles задают тип бота и его бизнес-идентичность.

Расположены в:

profiles/

Примеры:

profiles/photographer
profiles/tutor
profiles/writer
profiles/gallery

Profile определяет:

тексты

UI labels

titles

seed content / demo content

То есть один и тот же движок может работать как разные боты за счёт смены profile.

4. CMS

CMS позволяет редактировать контент прямо из Telegram.

Основные сущности:

banners
sections
items

Через CMS администратор может менять:

контент главной страницы

описания услуг

элементы портфолио

карточки галереи

другие контентные блоки

без изменения кода.

Сборка бота

Бот собирается из:

PROFILE + ENABLED PLUGINS

Примеры:

Бот фотографа
PROFILE=photographer
PLUGINS=booking,gallery
Бот репетитора
PROFILE=tutor
PLUGINS=booking
Бот автора
PROFILE=writer
PLUGINS=gallery
Модель веток репозитория

Текущая рабочая модель:

main

Историческая стабильная точка / ранний template checkpoint.

product/booking

Главная рабочая ветка текущего продукта и текущая сильная база проекта.

Короткие ветки задач

Создаются от product/booking:

feature/* — новая функция

fix/* — исправление бага

ux/* — улучшение интерфейса

chore/* — служебные правки

В будущем

При необходимости можно заводить:

product/* — отдельные продукты

client/* — клиентские кастомизации

Рабочий Git-процесс

Всегда начинаем от product/booking:

git checkout product/booking
git pull --ff-only
git checkout -b feature/my-feature

После работы:

git add .
git commit -m "feat(scope): description"
git push -u origin feature/my-feature

После merge:

git checkout product/booking
git pull --ff-only
git branch -d feature/my-feature
git push origin --delete feature/my-feature

Главное правило:

Никогда не коммитить напрямую в product/booking.
Всегда работать через короткую ветку задачи.
Development Checks
Установка зависимостей
pip install -r requirements.txt
Миграции Alembic

Применить миграции:

alembic upgrade head

Создать новую ревизию:

alembic revision -m "describe change"
Seed demo-данных
Важно:
- `SEED_DEMO=1` использовать только для пустой БД.
- Один profile = одна БД.
- Для другого profile используй новый `DB_URL` / новую БД.
python -m database.seed
Проверка синтаксиса
python -m compileall -q .
Тесты
pytest -q
Линтер
ruff check .

При необходимости автоисправления:

ruff check . --fix
Ключевая идея проекта

Этот репозиторий нужен для того, чтобы собирать разные Telegram-боты на одной платформе.

Вместо того чтобы писать каждого бота с нуля, проект комбинирует:

platform + plugins + profile

и на этой базе создаёт разные продукты.