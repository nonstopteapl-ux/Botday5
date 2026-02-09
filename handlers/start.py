from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
import structlog
from database import db
from keyboards.main_menu import get_main_menu
from utils.referral_links import extract_referrer_id
from google_sheets_worker import sheets_worker

logger = structlog.get_logger()
router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Команда /start"""
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Добавляем пользователя в БД
    db.add_user(user_id, username, first_name)
    
    # Проверяем реферальную ссылку
    args = message.text.split(maxsplit=1)
    if len(args) > 1:
        referrer_id = extract_referrer_id(args[1])
        if referrer_id and referrer_id != user_id:
            db.add_referral(referrer_id, user_id)
            logger.info("User referred", user_id=user_id, referrer_id=referrer_id)
            
            sheets_worker.log_action(
                referrer_id, 
                None, 
                "referral", 
                0, 
                f"New referral: @{username}"
            )
    
    # Приветственное сообщение
    welcome_text = """
<b>👊 Добро пожаловать в NFT-конкурс! 🎉</b>

Здесь ты можешь:
• 🎁 Участвовать в конкурсе NFT и получать звёзды
• ⭐ Приглашать друзей и зарабатывать
• 🔁 Делать репосты и получать награды
• 💎 Видеть лидеров по донатам
• 📩 Связаться с администратором

<i>Твои заработанные звёзды отображаются в меню</i>
"""
    
    user = db.get_user(user_id)
    stars = user.get("stars", 0) if user else 0
    
    welcome_text += f"\n\n⭐ <b>Твои звёзды: {stars}</b>"
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    """Вернуться в главное меню"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    stars = user.get("stars", 0) if user else 0
    
    menu_text = f"""
<b>👊 Главное меню</b>

Выбери действие:
⭐ <b>Твои звёзды: {stars}</b>
"""
    
    await callback.message.edit_text(
        menu_text,
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )
    await callback.answer()