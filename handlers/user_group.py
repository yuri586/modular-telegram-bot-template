# Модерация контента ботом в группах.
from string import punctuation
from aiogram import types, F, Router

user_group_router = Router()

restricted_words = {"кабана", "хомяк", "выхухоль", "крыса", "мышь"}

def clean_text(text: str):
    return text.translate(str.maketrans("", "", punctuation))

    

@user_group_router.message(F.text)
async def cleaner(message: types.Message):
    text = message.text
    if not text:
        return
    
    if restricted_words.intersection(text.lower().split()):
        user = message.from_user
        name = (user.first_name if user else None) or (user.full_name if user else None) or "кто-то"

        await message.answer(f"{name}, соблюдайте порядок в чате!")
        await message.delete()
        # await message.chat.ban(message.from_user.id)