from aiogram import Router, F, Bot
from aiogram.types import (
    CallbackQuery, Message, LabeledPrice, PreCheckoutQuery
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
import structlog
from database import db
from keyboards.main_menu import get_back_menu
from google_sheets_worker import sheets_worker
from config_reader import load_config

logger = structlog.get_logger()
router = Router()
config = load_config()

DONATION_AMOUNTS = [10, 50, 100, 500, 1000]

@router.callback_query(F.data == "donate")
async def donate_menu(callback: CallbackQuery):
    """Меню донатов"""
    await callback.answer()
    
    donate_text = """
💎 <b>Поддержи проект донатом</b>

Выбери сумму доната в Telegram Stars:
<i>Твои звёзды помогут развивать проект! 🌟</i>
"""
    
    kb = InlineKeyboardBuilder()
    
    for amount in DONATION_AMOUNTS:
        kb.button(text=f"⭐ {amount} XTR", callback_data=f"donate_{amount}")
    
    kb.button(text="⬅️ Назад", callback_data="back_to_menu")
    kb.adjust(2)
    
    await callback.message.edit_text(
        donate_text,
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.callback_query(F.data.startswith("donate_"))
async def start_donation(callback: CallbackQuery, bot: Bot):
    """Начать процесс доната"""
    amount = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    
    prices = [LabeledPrice(label="XTR", amount=amount)]
    
    kb = InlineKeyboardBuilder()
    kb.button(text=f"⭐ Оплатить {amount} XTR", pay=True)
    kb.button(text="❌ Отменить", callback_data="cancel_donate")
    kb.adjust(1)
    
    try:
        await bot.send_invoice(
            chat_id=user_id,
            title="💎 Донат для проекта NFT",
            description=f"Спасибо за поддержку! Ты отправляешь {amount} ⭐",
            payload=f"{amount}_stars_{user_id}",
            provider_token="",
            currency="XTR",
            prices=prices,
            reply_markup=kb.as_markup()
        )
        await callback.answer()
    except Exception as e:
        logger.error("Failed to send invoice", error=str(e))
        await callback.answer("❌ Ошибка при создании платежа", show_alert=True)

@router.pre_checkout_query()
async def pre_checkout_handler(query: PreCheckoutQuery):
    """Проверка перед платежом"""
    await query.answer(ok=True)

@router.message(F.successful_payment)
async def successful_payment(message: Message):
    """Обработка успешного платежа"""
    user_id = message.from_user.id
    username = message.from_user.username
    
    payload = message.successful_payment.invoice_payload
    amount = int(payload.split("_")[0])
    
    db.add_donation(user_id, amount)
    
    sheets_worker.log_action(
        user_id,
        username,
        "donation",
        amount,
        f"Transaction ID: {message.successful_payment.telegram_payment_charge_id}"
    )
    
    thank_text = f"""
🫡 <b>Спасибо за донат!</b>

Ты отправил ⭐ <b>{amount} звёзд</b>
Это огромная помощь для проекта! 💪

ID транзакции: <code>{message.successful_payment.telegram_payment_charge_id}</code>

<i>Спасибо за поддержку! 🌟</i>
"""
    
    await message.answer(
        thank_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "cancel_donate")
async def cancel_donate(callback: CallbackQuery):
    """Отмена доната"""
    await callback.answer("Донат отменён", show_alert=False)
    
    cancel_text = "❌ Ты отменил процесс доната.\n\nВозвращаемся в меню..."
    
    await callback.message.edit_text(
        cancel_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )