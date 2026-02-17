# Обработчики для личных сообщений с пользователем.




from webbrowser import get
from aiogram import F, types, Router
from aiogram.filters import CommandStart, Command, or_f
from aiogram.utils.formatting import as_list, as_marked_section, Bold
from filters.chat_types import ChatTypeFilter

from keyboards import reply

user_private_router = Router()
user_private_router.message.filter(ChatTypeFilter(chat_types=["private"])) 

# @user_private_router.message(CommandStart())
# async def start_cmd(message: types.Message) -> None:
#     await message.answer("Привет, я виртуальный помощник!", 
#                          reply_markup=reply.start_kb3.as_markup(
#                              resize_keyboard=True,
#                              input_field_placeholder="Что вас интересует?"))
    
@user_private_router.message(CommandStart())
async def start_cmd(message: types.Message) -> None:
    await message.answer(
        "Привет, я виртуальный помощник!",
        reply_markup=reply.get_keyboard(
            "Меню",
            "О магазине",
            "Варианты доставки",
            "Варианты оплаты",
            "Оставить отзыв",
            placeholder="Что вас интересует?",
            sizes=(2, 1, 2),

        ),
    )

    

@user_private_router.message(or_f(Command("menu"), (F.text.casefold() == "меню")))
async def menu_cmd(message: types.Message) -> None:
    await message.answer("Вот меню:,", reply_markup=reply.del_kbd)


@user_private_router.message(F.text.casefold() == "о магазине")
@user_private_router.message(Command("about"))
async def about_cmd(message: types.Message) -> None:
    if message.text:   
        await message.answer("О нас:")

@user_private_router.message(F.text.casefold() == "варианты оплаты")
@user_private_router.message(Command("payment"))
async def payment_cmd(message: types.Message) -> None:

    text = as_marked_section(
        Bold("Варианты оплаты:"),
            "Наличные при получении",
            "Банковская карта онлайн",
            "Электронные кошельки (например, PayPal, Яндекс.Деньги)",
            "Банковский перевод",
            marker='✅'
            
        )
           
    if message.text:
        await message.answer(text.as_html())


@user_private_router.message(F.text.casefold().contains("доставк"))
@user_private_router.message(Command("shipping"))
async def shipping_cmd(message: types.Message) -> None:

    text = as_list(
        as_marked_section(
            Bold("Варианты доставки:"),
            "Доставка курьером",
            "Самовывоз из магазина",
            "Почта России",
            marker='✅'
            
        ),
        as_marked_section(
            Bold("Нельзя:"),
            "почта",
            "голуби",
            marker='❌'
        ),
        sep="\n-----------------------\n"
    )
           
    if message.text:
        await message.answer(text.as_html())

@user_private_router.message(F.contact)
async def get_contact(message: types.Message) -> None:
    await message.answer(f"контакт получен")
    await message.answer(str(message.contact))

@user_private_router.message(F.location)
async def get_location(message: types.Message) -> None:
    await message.answer(f"локация получена")
    await message.answer(str(message.location))