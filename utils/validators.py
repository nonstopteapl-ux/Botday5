from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
import structlog

logger = structlog.get_logger()

async def check_user_subscription(bot: Bot, user_id: int, channel_url: str) -> bool:
    """
    Проверить подписку пользователя на канал
    """
    try:
        channel_name = channel_url.split("/")[-1]
        
        member = await bot.get_chat_member(f"@{channel_name}", user_id)
        
        if member.status in ["member", "administrator", "creator"]:
            logger.info("User subscribed", user_id=user_id, channel=channel_name)
            return True
        
        logger.info("User not subscribed", user_id=user_id, channel=channel_name)
        return False
    
    except TelegramBadRequest as e:
        logger.error("Failed to check subscription", user_id=user_id, error=str(e))
        return False
    except Exception as e:
        logger.error("Unexpected error in check_subscription", error=str(e))
        return False

async def check_all_subscriptions(bot: Bot, user_id: int, channels: list) -> bool:
    """Проверить подписку на все каналы"""
    for channel in channels:
        is_subscribed = await check_user_subscription(bot, user_id, channel)
        if not is_subscribed:
            return False
    return True