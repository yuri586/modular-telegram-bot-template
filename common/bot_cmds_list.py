# Список команд бота для разных типов чатов
from aiogram.types import BotCommand

private = [
    BotCommand(command='menu', description='Меню'),
    BotCommand(command='about', description='О боте'),
    BotCommand(command='payment', description='Варианты оплаты'),
    BotCommand(command='shipping', description='Варианты доставки'),
]
