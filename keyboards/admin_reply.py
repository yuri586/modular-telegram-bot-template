from keyboards.reply import get_keyboard

ADMIN_KB = get_keyboard(
    "Контент",
    "Услуги",
    "Слоты",
    "Записи",
    "Товары",
    placeholder="Админ: выбери действие",
    sizes=(2, 2, 1),
)

SHOP_KB = get_keyboard(
    "Добавить товар",
    "Товары",
    "Оставить отзыв",
    placeholder="Админ: выбери действие",
    sizes=(2, 1),
)
