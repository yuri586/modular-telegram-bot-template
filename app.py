# Точка входа в приложение
import asyncio

from aiogram import Bot, Dispatcher, types

from config import settings
from middlewares.debug import DebugUpdateMiddleware
from handlers.user_private import user_private_router
from common.bot_cmds_list import private


bot = Bot(token=settings.TOKEN)

dp = Dispatcher()
dp.update.middleware(DebugUpdateMiddleware())
dp.include_router(user_private_router)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)

    await bot.set_my_commands(
        commands=private,
        scope=types.BotCommandScopeAllPrivateChats(),
    )

    await dp.start_polling(
        bot,
        allowed_updates=settings.ALLOWED_UPDATES,
    )


if __name__ == "__main__":
    asyncio.run(main())
