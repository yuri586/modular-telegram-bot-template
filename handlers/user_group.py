# Модерация контента ботом в группах.
from aiogram import Bot
from aiogram.filters import Command
from common.admin_store import set_group_admins

from string import punctuation
from aiogram import types, F, Router
from filters.chat_types import ChatTypeFilter

user_group_router = Router()
user_group_router.message.filter(ChatTypeFilter(chat_types=["group", "supergroup"]))

restricted_words = {"кабан", "хомяк", "выхухоль", "крыса", "мышь"}

def clean_text(text: str):
    return text.translate(str.maketrans("", "", punctuation))

@user_group_router.message(Command("admin"))
async def update_admins(message: types.Message, bot: Bot):
    chat_id = message.chat.id

    admins = await bot.get_chat_administrators(chat_id)

    admin_ids = {
        member.user.id
        for member in admins
        if member.status in ("creator", "administrator")
    }

    set_group_admins(admin_ids)

    # Можно удалить команду, чтобы не засорять чат
    await message.delete()


@user_group_router.edited_message(F.text)
@user_group_router.message(F.text)
async def cleaner(message: types.Message):
    text = message.text
    if not text:
        return
    
    cleaned = clean_text(text.lower())

    if restricted_words.intersection(cleaned.split()):
        user = message.from_user
        name = (
            (user.first_name if user else None)
            or (user.full_name if user else None)
            or "кто-то"
        )

        await message.answer(f"{name}, соблюдайте порядок в чате!")
        await message.delete()