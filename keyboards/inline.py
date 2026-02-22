from aiogram import types
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import Mapping, cast


def get_inline_buttons(
    *,
    btns: Mapping[str, str],
    sizes: tuple[int, ...] = (2,),
) -> types.InlineKeyboardMarkup:

    keyboard = InlineKeyboardBuilder()

    for text, value in btns.items():
        if value.startswith(("http://", "https://", "tg://")):
            keyboard.add(InlineKeyboardButton(text=text, url=value))
        else:
            keyboard.add(InlineKeyboardButton(text=text, callback_data=value))

    return cast(types.InlineKeyboardMarkup, keyboard.adjust(*sizes).as_markup())