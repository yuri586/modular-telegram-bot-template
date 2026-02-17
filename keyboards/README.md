# keyboards — Reply-клавиатуры (aiogram 3)

Здесь я храню все подходы к ReplyKeyboard, чтобы:
- помнить "как было раньше" (учебные примеры);
- но использовать в проекте более удобный способ — функцию `get_keyboard()`.
Файл: `reply.py`
---

### 1) Подход №1 — ReplyKeyboardMarkup руками (manual)
Когда подходит: 1-2 клавиатуры, максимум прозрачности.  
Минус: много кода, тяжело поддерживать.

```python
from keyboards.reply import start_kb_manual

await message.answer("Выберите:", reply_markup=start_kb_manual)
```

### 2) Подход №2 — ReplyKeyboardBuilder (ручная сборка)
Когда подходит: нужно `adjust()`, `row()`, `attach()`, сложная раскладка.  
Минус: всё равно часто много строк.

```python
from keyboards.reply import start_kb_builder_plus

await message.answer(
    "Меню:",
    reply_markup=start_kb_builder_plus.as_markup(resize_keyboard=True)
)
```

### 3) Подход №3 — функция `get_keyboard()` (основной)
Идея: 80% клавиатур делаются одинаково — список кнопок + размеры рядов.

Плюсы:
- меньше копипаста;
- единый стиль;
- быстро делать клавиатуры для FSM-шагов.

```python
from keyboards.reply import get_keyboard

kb = get_keyboard(
    "Да",
    "Нет",
    placeholder="Выберите вариант",
    sizes=(2,)
)

await message.answer("Продолжаем?", reply_markup=kb)
```


### Как это дружит с FSM
Правило простое:
- на каждом шаге FSM показываем свою клавиатуру (или убираем её `ReplyKeyboardRemove()`);
- не усложняем — сначала "работает", потом "красиво".

```python
from keyboards.reply import get_keyboard, del_kbd

step1_kb = get_keyboard("Имя", "Отмена", sizes=(2,))
step2_kb = get_keyboard("Телефон", "Отмена", request_contact=0, sizes=(1, 1))
```

### Рекомендация по организации
В `reply.py`:
- `*_manual` — старые учебные примеры (не выкидывать);
- `*_builder` — builder-эксперименты;
- `start_kb`, `start_kb_with_review`, и т.п. — рабочие клавиатуры проекта;
- `get_keyboard()` — базовый инструмент.
