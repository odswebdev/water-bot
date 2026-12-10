import logging
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from .db import OrderRepository

log = logging.getLogger(__name__)
router = Router()

class OrderForm(StatesGroup):
    volume = State(); quantity = State(); name = State(); phone = State(); address = State(); confirm = State()

def cancel_keyboard():
    builder = ReplyKeyboardBuilder(); builder.button(text="Отмена"); return builder.as_markup(resize_keyboard=True)

def menu_keyboard():
    builder = ReplyKeyboardBuilder(); builder.button(text="Новая заявка"); return builder.as_markup(resize_keyboard=True)

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear(); await message.answer("Добро пожаловать! Закажите питьевую воду.", reply_markup=menu_keyboard())

@router.message(Command("cancel"))
@router.message(F.text.casefold() == "отмена")
async def cancel(message: Message, state: FSMContext):
    await state.clear(); await message.answer("Заявка отменена.", reply_markup=menu_keyboard())

@router.message(F.text == "Новая заявка")
async def begin(message: Message, state: FSMContext):
    await state.set_state(OrderForm.volume)
    builder = ReplyKeyboardBuilder(); builder.button(text="5 л"); builder.button(text="19 л"); builder.button(text="Отмена")
    await message.answer("Выберите объём бутыли:", reply_markup=builder.as_markup(resize_keyboard=True))

@router.message(OrderForm.volume)
async def volume(message: Message, state: FSMContext):
    value = message.text.replace(" л", "") if message.text else ""
    if value not in {"5", "19"}: return await message.answer("Выберите 5 л или 19 л.")
    await state.update_data(volume_liters=int(value)); await state.set_state(OrderForm.quantity)
    await message.answer("Сколько бутылей нужно? Введите число от 1 до 100.", reply_markup=cancel_keyboard())

@router.message(OrderForm.quantity)
async def quantity(message: Message, state: FSMContext):
    if not message.text or not message.text.isdigit() or not 1 <= int(message.text) <= 100:
        return await message.answer("Введите целое число от 1 до 100.")
    await state.update_data(quantity=int(message.text)); await state.set_state(OrderForm.name)
    await message.answer("Ваше имя:", reply_markup=cancel_keyboard())

@router.message(OrderForm.name)
async def name(message: Message, state: FSMContext):
    if not message.text or not 2 <= len(message.text.strip()) <= 100: return await message.answer("Введите имя (2–100 символов).")
    await state.update_data(customer_name=message.text.strip()); await state.set_state(OrderForm.phone)
    await message.answer("Телефон для связи:", reply_markup=cancel_keyboard())

@router.message(OrderForm.phone)
async def phone(message: Message, state: FSMContext):
    value = (message.text or "").strip()
    digits = sum(char.isdigit() for char in value)
    if digits < 7 or len(value) > 30: return await message.answer("Введите корректный номер телефона.")
    await state.update_data(phone=value); await state.set_state(OrderForm.address)
    await message.answer("Адрес доставки:", reply_markup=cancel_keyboard())

@router.message(OrderForm.address)
async def address(message: Message, state: FSMContext):
    if not message.text or not 5 <= len(message.text.strip()) <= 300: return await message.answer("Введите адрес (5–300 символов).")
    await state.update_data(address=message.text.strip()); data = await state.get_data(); await state.set_state(OrderForm.confirm)
    builder = InlineKeyboardBuilder(); builder.button(text="Подтвердить", callback_data="order:confirm"); builder.button(text="Отмена", callback_data="order:cancel")
    await message.answer(f"Проверьте заявку:\nОбъём: {data['volume_liters']} л × {data['quantity']}\nИмя: {data['customer_name']}\nТелефон: {data['phone']}\nАдрес: {data['address']}", reply_markup=builder.as_markup())

@router.callback_query(OrderForm.confirm, F.data == "order:cancel")
async def cancel_callback(callback: CallbackQuery, state: FSMContext):
    await state.clear(); await callback.message.edit_text("Заявка отменена."); await callback.answer()

@router.callback_query(OrderForm.confirm, F.data == "order:confirm")
async def confirm(callback: CallbackQuery, state: FSMContext, bot: Bot, repo: OrderRepository, admin_ids: list[int]):
    data = await state.get_data()
    order = repo.create(user_id=callback.from_user.id, **data)
    await state.clear(); await callback.message.edit_text(f"Заявка №{order.id} принята! Мы свяжемся с вами."); await callback.answer()
    notice = f"Новая заявка №{order.id}\n{order.volume_liters} л × {order.quantity}\n{order.customer_name}\n{order.phone}\n{order.address}"
    for admin_id in admin_ids:
        try: await bot.send_message(admin_id, notice)
        except Exception: log.exception("Cannot notify admin %s", admin_id)

def create_dispatcher(repo: OrderRepository, admin_ids: list[int]) -> Dispatcher:
    dispatcher = Dispatcher(repo=repo, admin_ids=admin_ids); dispatcher.include_router(router); return dispatcher
