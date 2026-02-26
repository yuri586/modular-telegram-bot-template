from keyboards.reply import get_keyboard

ADMIN_KB = get_keyboard(
    "Контент",
    "Товары",
    placeholder="Админ: выбери действие",
    sizes=(2,),
)

SHOP_KB = get_keyboard(
    "Добавить товар",
    "Товары",
    "Оставить отзыв",
    placeholder="Админ: выбери действие",
    sizes=(2, 1),
)