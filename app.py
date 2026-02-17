# Точка входа в приложение
import asyncio

from aiogram import Dispatcher, types
from aiogram.enums import ParseMode
from common.debug_bot import DebugBot

from config import settings
from middlewares.debug import DebugUpdateMiddleware
from handlers.admin_private import admin_router
from handlers.user_private import user_private_router
from common.bot_cmds_list import private
from handlers.user_group import user_group_router



from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

bot = DebugBot(
    token=settings.TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)


dp = Dispatcher()
dp.update.middleware(DebugUpdateMiddleware())

dp.include_router(user_private_router)
dp.include_router(user_group_router)
dp.include_router(admin_router)



async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    # Удаляем все команды меню, чтобы не было конфликтов
    #await bot.delete_my_commands(scope=types.BotCommandScopeAllPrivateChats())  
    await bot.set_my_commands(commands=private, scope=types.BotCommandScopeAllPrivateChats())
    await dp.start_polling(bot, allowed_updates=settings.ALLOWED_UPDATES)


if __name__ == "__main__":
    asyncio.run(main())
