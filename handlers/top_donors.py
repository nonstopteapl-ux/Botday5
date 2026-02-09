from aiogram import Router, F
from aiogram.types import CallbackQuery
import structlog
from database import db
from keyboards.main_menu import get_back_menu

logger = structlog.get_logger()
router = Router()

@router.callback_query(F.data == "top_donors_view")
async def top_donors(callback: CallbackQuery):
    """Показать топ донатеров"""
    await callback.answer()
    
    top_donors_list = db.get_top_donors(limit=10)
    
    donors_text = "💎 <b>Топ-донатеры месяца</b>\n\n"
    
    if not top_donors_list:
        donors_text += "<i>Пока никто не пожертвовал...⏳</i>"
    else:
        for i, donor in enumerate(top_donors_list, 1):
            username = donor.get("username") or f"user_{donor.get('user_id')}"
            donations = donor.get("donations", 0)
            
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            donors_text += f"{medal} @{username} — ⭐ {donations}\n"
    
    donors_text += """

🎉 <b>Призы:</b>
Топ-донатеры получают эксклюзивные NFT!

💡 Каждый донат помогает развивать проект.
Спасибо за поддержку! 🙏
"""
    
    await callback.message.edit_text(
        donors_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )