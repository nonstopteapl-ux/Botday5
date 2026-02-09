import json
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime
import structlog

logger = structlog.get_logger()

class LocalDatabase:
    """Локальный кеш данных пользователей"""
    
    def __init__(self, db_file: str = "users_db.json"):
        self.db_file = Path(db_file)
        self.users: Dict = {}
        self.load()
    
    def load(self):
        """Загрузить БД с диска"""
        if self.db_file.exists():
            with open(self.db_file, "r", encoding="utf-8") as f:
                self.users = json.load(f)
    
    def save(self):
        """Сохранить БД на диск"""
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(self.users, f, ensure_ascii=False, indent=2)
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получить пользователя"""
        return self.users.get(str(user_id))
    
    def add_user(self, user_id: int, username: str, first_name: str):
        """Добавить нового пользователя"""
        user_id_str = str(user_id)
        if user_id_str not in self.users:
            self.users[user_id_str] = {
                "user_id": user_id,
                "username": username,
                "first_name": first_name,
                "stars": 0,
                "nft_contest": False,
                "referrals": [],
                "reposts": [],
                "donations": 0,
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            self.save()
            logger.info("New user added", user_id=user_id)
    
    def update_stars(self, user_id: int, amount: int, action: str):
        """Обновить звёзды"""
        user_id_str = str(user_id)
        if user_id_str in self.users:
            self.users[user_id_str]["stars"] = self.users[user_id_str].get("stars", 0) + amount
            self.users[user_id_str]["updated_at"] = datetime.now().isoformat()
            self.save()
            logger.info("Stars updated", user_id=user_id, amount=amount, action=action)
    
    def add_referral(self, user_id: int, referred_user_id: int):
        """Добавить реферала"""
        user_id_str = str(user_id)
        if user_id_str in self.users:
            if referred_user_id not in self.users[user_id_str]["referrals"]:
                self.users[user_id_str]["referrals"].append(referred_user_id)
                self.save()
    
    def mark_nft_contest(self, user_id: int):
        """Отметить участие в конкурсе"""
        user_id_str = str(user_id)
        if user_id_str in self.users:
            self.users[user_id_str]["nft_contest"] = True
            self.save()
    
    def add_repost(self, user_id: int, post_id: str):
        """Добавить репост"""
        user_id_str = str(user_id)
        if user_id_str in self.users:
            if post_id not in self.users[user_id_str]["reposts"]:
                self.users[user_id_str]["reposts"].append(post_id)
                self.save()
    
    def add_donation(self, user_id: int, amount: int):
        """Добавить донат"""
        user_id_str = str(user_id)
        if user_id_str in self.users:
            self.users[user_id_str]["donations"] += amount
            self.save()
    
    def get_top_donors(self, limit: int = 10) -> List[Dict]:
        """Получить топ донатеров"""
        sorted_users = sorted(
            self.users.values(),
            key=lambda x: x.get("donations", 0),
            reverse=True
        )
        return sorted_users[:limit]
    
    def count_all_users(self) -> int:
        """Количество пользователей"""
        return len(self.users)

# Глобальный объект БД
db = LocalDatabase()