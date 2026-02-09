from aiogram import Dispatcher
from middlewares.user_middleware import UserMiddleware
from handlers import (
    start, nft_contest, referral, repost, donate, top_donors
)

def setup_dispatcher() -> Dispatcher:
    """Настройка диспетчера"""
    dp = Dispatcher()
    
    # Регистрируем мидлварь
    dp.message.outer_middleware(UserMiddleware())
    dp.callback_query.outer_middleware(UserMiddleware())
    dp.pre_checkout_query.outer_middleware(UserMiddleware())
    
    # Регистрируем роутеры
    dp.include_router(start.router)
    dp.include_router(nft_contest.router)
    dp.include_router(referral.router)
    dp.include_router(repost.router)
    dp.include_router(donate.router)
    dp.include_router(top_donors.router)
    
    return dp