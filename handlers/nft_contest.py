from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
import structlog
from database import db
from keyboards.main_menu import get_nft_contest_menu, get_back_menu
from utils.validators import check_all_subscriptions
from google_sheets_worker import sheets_worker
from config_reader import load_config

logger = structlog.get_logger()
router = Router()
config = load_config()

@router.callback_query(F.data == "nft_contest")
async def nft_contest_start(callback: CallbackQuery):
    """Начало конкурса NFT"""
    await callback.answer()
    
    channels_list = [
        config.channels.channel_1,
        config.channels.channel_2,
        config.channels.channel_3,
        config.channels.channel_4,
        config.channels.channel_5,
    ]
    
    channels_text = "📺 <b>Подпишись на все эти каналы:</b>\n\n"
    for i, channel in enumerate(channels_list, 1):
        channels_text += f"{i}. {channel}\n"
    
    channels_text += f"""
<i>После подписки на все каналы, нажми кнопку ниже ✅</i>

<b>Награда:</b> ⭐ {config.stars.nft_contest} звёзд
"""
    
    await callback.message.edit_text(
        channels_text,
        reply_markup=get_nft_contest_menu(),
        parse_mode="HTML"
    )

@router.callback_query(F.data == "nft_verify")
async def nft_verify(callback: CallbackQuery, bot: Bot):
    """Проверить подписку на каналы"""
    user_id = callback.from_user.id
    username = callback.from_user.username
    
    channels_list = [
        config.channels.channel_1,
        config.channels.channel_2,
        config.channels.channel_3,
        config.channels.channel_4,
        config.channels.channel_5,
    ]
    
    # Проверяем подписку на все каналы
    is_subscribed = await check_all_subscriptions(bot, user_id, channels_list)
    
    if not is_subscribed:
        await callback.answer(
            "❌ Ты подписан не на все каналы!",
            show_alert=True
        )
        return
    
    # Проверяем, уже ли участвует
    user = db.get_user(user_id)
    if user and user.get("nft_contest"):
        await callback.answer(
            "✅ Ты уже участвуешь в конкурсе!",
            show_alert=True
        )
        return
    
    # Добавляем звёзды и отмечаем участие
    db.mark_nft_contest(user_id)
    db.update_stars(user_id, config.stars.nft_contest, "nft_contest")
    
    # Логируем в Google Sheets
    sheets_worker.log_action(
        user_id,
        username,
        "nft_contest",
        config.stars.nft_contest,
        "Successfully subscribed to all channels"
    )
    
    success_text = f"""
✅ <b>Поздравляем!</b>

Ты успешно подписался на все каналы!

⭐ <b>+{config.stars.nft_contest} звёзд</b>

Давай приглашать друзей и зарабатывать больше! 🚀
"""
    
    await callback.message.edit_text(
        success_text,
        reply_markup=get_back_menu(),
        parse_mode="HTML"
    )
    await callback.answer("✅ Награда зачислена!", show_alert=True)

@router.callback_query(F.data == "nft_show_channels")
async def nft_show_channels(callback: CallbackQuery):
    """Показать каналы заново"""
    await nft_contest_start(callback)