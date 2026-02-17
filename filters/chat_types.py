from aiogram.filters import Filter
from aiogram import types

from config import settings
from common.admin_store import get_group_admins


class ChatTypeFilter(Filter):
    def __init__(self, chat_types: list[str]):
        self.chat_types = chat_types

    async def __call__(self, message: types.Message) -> bool:
        return message.chat.type in self.chat_types


class IsAdmin(Filter):
    async def __call__(self, message: types.Message) -> bool:
        if not message.from_user:
            return False

        user_id = message.from_user.id

        # Режим A — ADMIN_IDS из настроек
        if user_id in settings.ADMIN_IDS:
            return True

        # Режим B — админы группы
        if user_id in get_group_admins():
            return True

        return False
