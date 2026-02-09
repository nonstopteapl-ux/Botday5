from config_reader import load_config

def generate_referral_link(user_id: int) -> str:
    """Генерировать реферальную ссылку"""
    config = load_config()
    bot_channel = config.bot.bot_channel
    bot_username = bot_channel.split("/")[-1]
    return f"https://t.me/{bot_username}?start={user_id}"

def extract_referrer_id(start_param: str) -> int:
    """Извлечь ID реферера из start параметра"""
    try:
        return int(start_param)
    except (ValueError, TypeError):
        return None