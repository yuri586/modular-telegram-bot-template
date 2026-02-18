import stat
from aiogram import F, Router, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from filters.chat_types import ChatTypeFilter, IsAdmin
from keyboards.reply import get_keyboard


admin_router = Router()
admin_router.message.filter(ChatTypeFilter(["private"]), IsAdmin())


# ---------------- Админ-клавиатура ----------------

ADMIN_KB = get_keyboard(
    "Добавить товар",
    "Изменить товар",
    "Удалить товар",
    "Я так, просто посмотреть зашел",
    placeholder="Выберите действие",
    sizes=(2, 1, 1),
)


@admin_router.message(Command("admin"))
async def admin_menu(message: types.Message):
    await message.answer("Что хотите сделать?", reply_markup=ADMIN_KB)


@admin_router.message(F.text == "Я так, просто посмотреть зашел")
async def starring_at_product(message: types.Message):
    await message.answer("ОК, вот список товаров")


@admin_router.message(F.text == "Изменить товар")
async def change_product(message: types.Message):
    await message.answer("ОК, вот список товаров")


@admin_router.message(F.text == "Удалить товар")
async def delete_product(message: types.Message):
    await message.answer("Выберите товар(ы) для удаления")


# ---------------- FSM: Добавление товара ----------------

class AddProduct(StatesGroup):
    # TEXT
    title = State()
    # TEXT
    description = State()
    # NUMBER
    price = State()
    # PHOTO
    photo = State()

    texts = {
        "AddProduct:title": "Введите название заново:",
        "AddProduct:description": "Введите описание заново:",
        "AddProduct:price": "Введите стоимость заново:",
        "AddProduct:photo": "Отправьте фото заново:",
    }


# --- Старт FSM ---
@admin_router.message(StateFilter(None), F.text == "Добавить товар")
async def add_product_start(message: types.Message, state: FSMContext):
    await message.answer(
        "Введите название товара",
        reply_markup=types.ReplyKeyboardRemove(),
    )
    await state.set_state(AddProduct.title)


# --- Отмена ---
@admin_router.message(StateFilter("*"), Command("отмена"))
@admin_router.message(StateFilter("*"), F.text.casefold() == "отмена")
async def cancel_handler(message: types.Message, state: FSMContext):

    if await state.get_state() is None:
        return

    await state.clear()
    await message.answer("Действия отменены", reply_markup=ADMIN_KB)


# --- Назад ---
@admin_router.message(StateFilter("*"), Command("назад"))
@admin_router.message(StateFilter("*"), F.text.casefold() == "назад")
async def back_step_handler(message: types.Message, state: FSMContext):
    current = await state.get_state()

    if current is None:
        await message.answer("Нет активного действия. Напишите /admin.")
        return

    if current == AddProduct.title.state:
        await message.answer(
            'Предыдущего шага нет. Введите название или напишите "отмена".'
        )
        return

    previous = None
    for step in AddProduct.__all_states__:
        if step.state == current:
            if previous is None or previous.state is None:
                await message.answer('Предыдущего шага нет. Напишите "отмена".')
                return

            await state.set_state(previous)
            hint = AddProduct.texts.get(previous.state, "Введите данные заново:")

            await message.answer(f"Ок, вернулись назад.\n{hint}")
            return
        previous = step


# ---------------- Шаги FSM ----------------

# --- TITLE ---
@admin_router.message(AddProduct.title, F.text)
async def add_title(message: types.Message, state: FSMContext):
    text = message.text
    if text is None:
        return

    if len(text) > 100:
        await message.answer("Название не должно превышать 100 символов.")
        return

    await state.update_data(title=text)
    await message.answer('Введите описание товара ("назад" / "отмена")')
    await state.set_state(AddProduct.description)


@admin_router.message(AddProduct.title)
async def add_title_invalid(message: types.Message):
    await message.answer("Введите текстовое название товара.")


# --- DESCRIPTION ---
@admin_router.message(AddProduct.description, F.text)
async def add_description(message: types.Message, state: FSMContext):
    text = message.text
    if text is None:
        await message.answer("Ошибка: текст не получен.")
        return
    await state.update_data(description=text)
    await message.answer('Введите стоимость товара ("назад" / "отмена")')
    await state.set_state(AddProduct.price)


@admin_router.message(AddProduct.description)
async def add_description_invalid(message: types.Message):
    await message.answer("Введите текстовое описание товара.")


# --- PRICE ---
@admin_router.message(AddProduct.price, F.text)
async def add_price(message: types.Message, state: FSMContext):
    text = message.text
    if text is None:
        return
    raw = text.replace(",", ".").strip()

    try:
        float(raw)
    except ValueError:
        await message.answer("Введите корректное число. Пример: 1999 или 1999.50")
        return
    await state.update_data(price=raw)
    await message.answer('Отправьте фото товара ("назад" / "отмена")')
    await state.set_state(AddProduct.photo)


@admin_router.message(AddProduct.price)
async def add_price_invalid(message: types.Message):
    await message.answer("Введите стоимость числом.")


# --- PHOTO ---
@admin_router.message(AddProduct.photo, F.photo)
async def add_photo(message: types.Message, state: FSMContext):
    photos = message.photo
    if not photos:
        return
    await state.update_data(photo=photos[-1].file_id)

    data = await state.get_data()
    await message.answer("✅ Товар добавлен", reply_markup=ADMIN_KB)
    await message.answer(
        f"Название: {data['title']}\n"
        f"Описание: {data['description']}\n"
        f"Цена: {data['price']}\n"
        f"Фото: {data['photo']}"
)


    await state.clear()


@admin_router.message(AddProduct.photo)
async def add_photo_invalid(message: types.Message):
    await message.answer("Нужно отправить изображение.")
