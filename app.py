# app.py
# Точка входа в приложение

import asyncio

from aiogram import Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from common.debug_bot import DebugBot
from common.bot_cmds_list import private
from common.logging import setup_logging
from config import settings
from database.engine import session_maker
from middlewares.db import DataBaseSession
from middlewares.debug import DebugUpdateMiddleware

from handlers.errors import router as errors_router

from handlers.user_private import user_private_router
from handlers.admin_cms import admin_cms_router
from handlers.menu_routes import register_menu_routes
from common.capabilities import caps as get_caps
from profiles.registry import get_profile

# ----------------------------
# BOT + DISPATCHER (core)
# ----------------------------
bot = DebugBot(
    token=settings.TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)

dp = Dispatcher()
register_menu_routes()  # <-- ВАЖНО: до start_polling, один раз за процесс
dp.include_router(errors_router)


c = get_caps()  
# ----------------------------
# MIDDLEWARES
# ----------------------------
if c.debug_mw:
    dp.update.middleware(DebugUpdateMiddleware())

dp.update.middleware(DataBaseSession(session_pool=session_maker))

# ----------------------------
# CORE ROUTERS (always on)
# ----------------------------
dp.include_router(user_private_router)
dp.include_router(admin_cms_router)


# ----------------------------
# OPTIONAL PLUGINS (toggle from .env via settings)
# ----------------------------


if c.booking:
    from plugins.booking.handlers_user_booking import booking_user_router
    from plugins.booking.handlers_admin_services import services_admin_router
    from plugins.booking.handlers_admin_timeslots import timeslots_admin_router
    from plugins.booking.handlers_admin_booking import bookings_admin_router

    dp.include_router(booking_user_router)
    dp.include_router(services_admin_router)
    dp.include_router(timeslots_admin_router)
    dp.include_router(bookings_admin_router)

if c.groups:
    from plugins.groups.handlers_user_group import user_group_router
    dp.include_router(user_group_router)

if c.shop:
    from plugins.shop.handlers_admin_private import admin_router as shop_admin_router
    dp.include_router(shop_admin_router)

# ----------------------------
# STARTUP
# ----------------------------
async def on_startup(bot: DebugBot) -> None:
    # Safety: запрет вайпа в prod
    if settings.ENV == "prod" and settings.RESET_DB:
        raise RuntimeError("RESET_DB disabled in prod. Use manual ops + backup/restore.")

    # ВАЖНО: схема БД создаётся/обновляется СНАРУЖИ:
    # alembic upgrade head

    profile = get_profile(settings.DEMO_PROFILE)

    # Seed только по явному флагу
    if settings.SEED_DEMO:
        async with session_maker() as session:
            await profile.seed(session)

def _private_commands_for_caps(c):
    # private — твой текущий список команд (BotCommand)
    cmds = list(private)

    if not c.booking:
        blocked = {"booking", "mybookings"}
        cmds = [x for x in cmds if x.command not in blocked]

    # сюда потом добавишь shop/leads если у них есть команды
    return cmds

async def main() -> None:
    setup_logging(settings.LOG_LEVEL)
    dp.startup.register(on_startup)

    await bot.delete_webhook(drop_pending_updates=True)

    await bot.set_my_commands(
        commands=_private_commands_for_caps(c),  # <-- ВОТ ЭТО поменяли
        scope=types.BotCommandScopeAllPrivateChats(),
    )

    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
