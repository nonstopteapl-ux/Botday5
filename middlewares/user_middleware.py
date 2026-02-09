from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from database import db

class UserMiddleware(BaseMiddleware):
    """Инициализация пользователя в БД"""

    async def __call__(self, handler, event, data):
        user = None

        if isinstance(event, Message):
            user = event.from_user
        elif isinstance(event, CallbackQuery):
            user = event.from_user

        if user:
            user_id = user.id
            username = user.username or f"user_{user_id}"
            first_name = user.first_name or "Пользователь"

            if not db.get_user(user_id):
                db.add_user(user_id, username, first_name)

        return await handler(event, data)
