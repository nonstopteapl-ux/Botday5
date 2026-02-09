from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
import structlog
from database import db
from keyboards.main_menu import get_back_menu
from google_sheets_worker import sheets_worker
from config_reader import load_config

logger = structlog.get_logger()
router = Router()
config = load_config()

REPOST_POST_ID = "nft_post_1"

@router.callback_query(F.data == "repost_info")
async def repost_info(callback: CallbackQuery):
    """Показать информацию о репосте"""
    await callback.answer()
    
    repost_text = f"""
🔁 <b>Сделай репост и получи звёзды</b>

Вот ссылка на пост для репоста:
{config.links.nft_guide}

<b>Инструкция:</b>
1️⃣ Нажми на ссылку выше
2️⃣ Скопируй пост в свой аккаунт
3️⃣ Вернись сюда и нажми кнопку ✅

<b>Награда:</b> ⭐ {config.stars.repost} звёзд
"""
    
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Я сделал репост", callback_data="repost_confirm")
    kb.button(text="⬅️ Назад", callback_data="back_to_menu")
    kb.adjust(1)
    
    await callback.message.edit_text(
        repost_text,
        reply_markup=kb.as_markup(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "repost_confirm")
async def repost_confirm(callback: CallbackQuery):
    """Подтверждение репоста"""
    user_id = callback.from_user.id
    username = callback.from_user.username
    
    user = db.get_user(user_id)
    
    # Проверяем, уже ли делал репост
    if user and REPOST_POST_ID in user.get("reposts", []):
        await callback.answer(
            "❌ Ты уже получил награду за этот репост!",
            show_alert=True
        )
        return
    
    # Добавляем звёзды
    db.add_repost(user_id, REPOST_POST_ID)
    db.update_stars(user_id, config.stars.repost, "repost")
    
    # Логируем в Google Sheets
    sheets_worker.log_action(
        user_id,
        username,
        "repost",
        config.stars.repost,
        f"Reposted post {REPOST_POST_ID}"
    )
    
    success_text = f"""
✅ <b>Спасибо за репост!</b>

⭐ <b>+{config.stars.repost} звёзд</b>

Продолжай участвовать! 🚀
"""
    
    await callback.message.edit_text(
        success_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )
    await callback.answer("✅ Награда зачислена!", show_alert=True)