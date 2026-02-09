from aiogram import Router, F
from aiogram.types import CallbackQuery
import structlog
from database import db
from keyboards.main_menu import get_referral_menu, get_back_menu
from utils.referral_links import generate_referral_link
from google_sheets_worker import sheets_worker
from config_reader import load_config

logger = structlog.get_logger()
router = Router()
config = load_config()

@router.callback_query(F.data == "referral_start")
async def referral_start(callback: CallbackQuery):
    """Начало реферальной программы"""
    await callback.answer()
    
    referral_text = """
⭐ <b>Реферальная программа</b>

Приглашай друзей и получай звёзды:
• 3 друга → ⭐ 5 звёзд
• 6 друзей → ⭐ 10 звёзд

💡 <i>Каждый уникальный друг, который присоединится по твоей ссылке, считается</i>

Что дальше?
1️⃣ Получи свою уникальную ссылку
2️⃣ Поделись ей с друзьями
3️⃣ Собирай награды!
"""
    
    await callback.message.edit_text(
        referral_text,
        reply_markup=get_referral_menu(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "get_referral_link")
async def get_referral_link(callback: CallbackQuery):
    """Получить реферальную ссылку"""
    user_id = callback.from_user.id
    
    ref_link = generate_referral_link(user_id)
    
    link_text = f"""
🔗 <b>Твоя реферальная ссылка:</b>

<code>{ref_link}</code>

Отправь эту ссылку друзьям!
"""
    
    await callback.message.edit_text(
        link_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )
    await callback.answer()

@router.callback_query(F.data == "referral_progress")
async def referral_progress(callback: CallbackQuery):
    """Показать прогресс реферальной программы"""
    user_id = callback.from_user.id
    user = db.get_user(user_id)
    
    referral_count = len(user.get("referrals", [])) if user else 0
    stars = user.get("stars", 0) if user else 0
    
    progress_text = f"""
📊 <b>Твой прогресс реферальной программы</b>

Приглашённых друзей: <b>{referral_count}</b>

<b>Награды:</b>
• 3 друга → ⭐ {config.stars.referral_3} 
  Статус: {"✅ Получена" if referral_count >= 3 else "⏳ Нужно ещё " + str(3 - referral_count)}
  
• 6 друзей → ⭐ {config.stars.referral_6}
  Статус: {"✅ Получена" if referral_count >= 6 else "⏳ Нужно ещё " + str(6 - referral_count)}

<b>Всего звёзд: {stars}</b>

💡 Продолжай приглашать друзей!
"""
    
    await callback.message.edit_text(
        progress_text,
        reply_markup=get_referral_menu(),
        parse_mode="HTML"
    )
    await callback.answer()