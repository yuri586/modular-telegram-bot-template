from aiogram import Router, types
from aiogram.filters import Command

from filters.chat_types import ChatTypeFilter, IsAdmin


admin_router = Router()
admin_router.message.filter(ChatTypeFilter(["private"]), IsAdmin())


@admin_router.message(Command("admin"))
async def admin_menu(message: types.Message):
    await message.answer("Админ-меню (пока пусто).")
