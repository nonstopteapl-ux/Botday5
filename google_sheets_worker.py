import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from typing import List, Optional
import structlog
from config_reader import load_config

logger = structlog.get_logger()

class GoogleSheetsWorker:
    """Работа с Google Sheets"""
    
    def __init__(self):
        self.config = load_config()
        try:
            self.credentials = Credentials.from_service_account_file(
                self.config.google_sheets.credentials_file,
                scopes=['https://www.googleapis.com/auth/spreadsheets']
            )
            self.client = gspread.authorize(self.credentials)
            self.sheet = self.client.open_by_key(self.config.google_sheets.spreadsheet_id)
            self.worksheet = self.sheet.sheet1
            logger.info("Google Sheets connected successfully")
        except Exception as e:
            logger.warning("Google Sheets not available", error=str(e))
            self.worksheet = None
    
    def log_action(self, user_id: int, username: str, action: str, 
                   stars: int, comment: str = ""):
        """Логировать действие пользователя"""
        if not self.worksheet:
            logger.warning("Google Sheets not available, skipping log")
            return
        
        try:
            row = [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                user_id,
                username or f"user_{user_id}",
                action,
                stars,
                comment
            ]
            self.worksheet.append_row(row)
            logger.info("Action logged to Google Sheets", user_id=user_id, action=action)
        except Exception as e:
            logger.error("Failed to log action", error=str(e))
    
    def get_top_donors_from_sheet(self, limit: int = 10) -> List[dict]:
        """Получить топ донатеров из таблицы"""
        if not self.worksheet:
            return []
        
        try:
            records = self.worksheet.get_all_records()
            donations = [r for r in records if r.get("action") == "donation"]
            donor_dict = {}
            for rec in donations:
                user_id = rec.get("user_id")
                username = rec.get("username")
                stars = int(rec.get("stars", 0))
                if user_id not in donor_dict:
                    donor_dict[user_id] = {"user_id": user_id, "username": username, "total": 0}
                donor_dict[user_id]["total"] += stars
            
            sorted_donors = sorted(donor_dict.values(), key=lambda x: x["total"], reverse=True)
            return sorted_donors[:limit]
        except Exception as e:
            logger.error("Failed to get top donors", error=str(e))
            return []

# Глобальный объект
sheets_worker = GoogleSheetsWorker()