import asyncio
import structlog
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config_reader import load_config  # Только конфиг
from logs import get_structlog_config, LogConfig  # Логирование
from dispatcher import setup_dispatcher

# Настройка логирования
log_config = LogConfig(level="INFO")
get_structlog_config()
logger = structlog.get_logger()

async def main():
    """Главная функция запуска бота"""
    try:
        # Загружаем конфиг
        config = load_config()
        logger.info("Config loaded successfully")

        # Инициализируем бота
        bot = Bot(
            token=config.bot.token.get_secret_value(),
            default=DefaultBotProperties(
                parse_mode=ParseMode.HTML,
                link_preview_is_disabled=True,
            )
        )
        logger.info("Bot initialized")

        # Настраиваем диспетчер и роутеры
        dp: Dispatcher = setup_dispatcher()
        logger.info("Dispatcher setup completed")

        # Запускаем поллинг
        logger.info("Starting bot polling...")
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types(),
            skip_updates=False  # Не пропускать обновления платежей
        )

    except Exception as e:
        logger.error("Fatal error", error=str(e), exc_info=True)
        raise

    finally:
        await bot.session.close()
        logger.info("Bot session closed")


if __name__ == "__main__":
    asyncio.run(main())
