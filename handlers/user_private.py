# Обработчики для личных сообщений с пользователем.

from aiogram import types, Router
from aiogram.filters import CommandStart
from aiogram.filters.command import Command

user_private_router = Router()


@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message) -> None:
    await message.answer("Привет, я виртуальный помощник!")


@user_private_router.message(Command("menu"))
async def echo(message: types.Message) -> None:
    if message.text:
        await message.answer("Вот меню:")
