"""
Configuration module for Telegram Email Collection Bot
Handles environment variables and application settings
"""

import os
import json
import logging
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Debug: Log that config is being loaded
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)
logger.info("Loading configuration from environment variables...")


class Config:
    """Application configuration class"""
    
    # Bot configuration
    BOT_TOKEN: str = os.getenv('BOT_TOKEN', '')
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN is not set! Bot will not function properly.")
    else:
        logger.info("BOT_TOKEN loaded successfully")
    
    # Admin configuration
    ADMIN_ID: Optional[int] = None
    admin_id_str = os.getenv('ADMIN_ID', '')
    if admin_id_str:
        try:
            ADMIN_ID = int(admin_id_str)
            logger.info(f"ADMIN_ID loaded: {ADMIN_ID}")
        except ValueError:
            logger.error(f"ADMIN_ID is not a valid integer: {admin_id_str}")
    else:
        logger.warning("ADMIN_ID is not set. Admin commands will not work.")
    
    # Google Sheets configuration
    SHEETS_ENABLED: bool = os.getenv('SHEETS_ENABLED', 'false').lower() == 'true'
    SHEET_ID: str = os.getenv('SHEET_ID', '')
    GOOGLE_SHEETS_CREDS: Optional[dict] = None
    
    if SHEETS_ENABLED:
        logger.info("Google Sheets integration is enabled")
        creds_json = os.getenv('GOOGLE_SHEETS_CREDS', '')
        if creds_json:
            try:
                GOOGLE_SHEETS_CREDS = json.loads(creds_json)
                logger.info("Google Sheets credentials loaded successfully")
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse GOOGLE_SHEETS_CREDS JSON: {e}")
                SHEETS_ENABLED = False
        else:
            logger.warning("GOOGLE_SHEETS_CREDS not provided. Falling back to SQLite.")
            SHEETS_ENABLED = False
        
        if not SHEET_ID:
            logger.warning("SHEET_ID not provided. Falling back to SQLite.")
            SHEETS_ENABLED = False
        else:
            logger.info(f"Sheet ID: {SHEET_ID}")
    else:
        logger.info("Google Sheets integration is disabled. Using SQLite only.")
    
    # Database configuration
    SQLITE_DB_PATH: str = os.getenv('SQLITE_DB_PATH', 'emails.db')
    logger.info(f"SQLite database path: {SQLITE_DB_PATH}")
    
    # Rate limiting
    RATE_LIMIT_HOURS: int = int(os.getenv('RATE_LIMIT_HOURS', '24'))
    logger.info(f"Rate limit: 1 email per user per {RATE_LIMIT_HOURS} hours")
    
    # Privacy and compliance
    PRIVACY_POLICY_URL: str = os.getenv(
        'PRIVACY_POLICY_URL',
        'https://example.com/privacy-policy'
    )
    logger.info(f"Privacy policy URL: {PRIVACY_POLICY_URL}")
    
    # Bot messages (can be customized)
    WELCOME_MESSAGE: str = """
👋 Добро пожаловать!

Этот бот позволяет подписаться на нашу email-рассылку.

Нажмите кнопку ниже, чтобы ввести ваш email-адрес.

⚠️ Обратите внимание: вводя email, вы соглашаетесь с нашей политикой конфиденциальности.
Ваш email будет использован только для отправки информационных материалов и не будет передан третьим лицам.
"""
    
    CONSENT_MESSAGE: str = """
📧 Пожалуйста, отправьте ваш email-адрес.

✅ Подтверждая, вы соглашаетесь с нашей [политикой конфиденциальности]({policy_url}).

Ваш email будет использован только для отправки обновлений и новостей.
"""
    
    SUCCESS_MESSAGE: str = """
✅ Спасибо! Ваш email успешно сохранён.

Вы будете получать наши обновления на указанный адрес.
"""
    
    INVALID_EMAIL_MESSAGE: str = """
❌ Некорректный формат email-адреса.

Пожалуйста, введите правильный email (например: example@domain.com)
"""
    
    RATE_LIMIT_MESSAGE: str = """
⏰ Вы уже отправляли email недавно.

Попробуйте снова через {hours} часов.
"""
    
    ADMIN_NOT_AUTHORIZED: str = "❌ У вас нет прав для выполнения этой команды."


# Create config instance
config = Config()

logger.info("Configuration loaded successfully")
