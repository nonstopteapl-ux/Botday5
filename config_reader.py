import toml
from pydantic import BaseModel, SecretStr
from pathlib import Path

class BotConfig(BaseModel):
    token: SecretStr
    admin_id: int
    bot_channel: str

class GoogleSheetsConfig(BaseModel):
    spreadsheet_id: str
    credentials_file: str

class ChannelsConfig(BaseModel):
    channel_1: str
    channel_2: str
    channel_3: str
    channel_4: str
    channel_5: str

class LinksConfig(BaseModel):
    nft_guide: str
    admin_username: str

class StarsConfig(BaseModel):
    nft_contest: int
    repost: int
    referral_3: int
    referral_6: int

class Config(BaseModel):
    bot: BotConfig
    google_sheets: GoogleSheetsConfig
    channels: ChannelsConfig
    links: LinksConfig
    stars: StarsConfig

def load_config() -> Config:
    """Загрузить конфиг из config.toml"""
    config_path = Path("config.toml")
    if not config_path.exists():
        raise FileNotFoundError("config.toml не найден!")
    
    data = toml.load(config_path)
    return Config(**data)