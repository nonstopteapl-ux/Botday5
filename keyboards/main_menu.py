from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_main_menu() -> InlineKeyboardMarkup:
    """Главное меню"""
    kb = InlineKeyboardBuilder()
    
    kb.button(text="🎁 Участвовать в конкурсе NFT", callback_data="nft_contest")
    kb.button(text="⭐ Добавить участников", callback_data="referral_start")
    kb.button(text="🔁 Сделать репост", callback_data="repost_info")
    kb.button(text="💎 Топ-донатеры", callback_data="top_donors_view")
    kb.button(text="💰 Поддержать проект", callback_data="donate")
    kb.button(text="📩 Связь с админом", url="https://t.me/your_admin_username")
    
    kb.adjust(1)
    return kb.as_markup()

def get_nft_contest_menu() -> InlineKeyboardMarkup:
    """Меню конкурса NFT"""
    kb = InlineKeyboardBuilder()
    
    kb.button(text="✅ Подписался на все каналы", callback_data="nft_verify")
    kb.button(text="📋 Показать каналы заново", callback_data="nft_show_channels")
    kb.button(text="⬅️ Вернуться в меню", callback_data="back_to_menu")
    
    kb.adjust(1)
    return kb.as_markup()

def get_referral_menu() -> InlineKeyboardMarkup:
    """Меню реферальной программы"""
    kb = InlineKeyboardBuilder()
    
    kb.button(text="🔗 Получить мою реф. ссылку", callback_data="get_referral_link")
    kb.button(text="📊 Мой прогресс", callback_data="referral_progress")
    kb.button(text="⬅️ Вернуться в меню", callback_data="back_to_menu")
    
    kb.adjust(1)
    return kb.as_markup()

def get_back_menu() -> InlineKeyboardMarkup:
    """Кнопка назад в меню"""
    kb = InlineKeyboardBuilder()
    kb.button(text="⬅️ В главное меню", callback_data="back_to_menu")
    return kb.as_markup()