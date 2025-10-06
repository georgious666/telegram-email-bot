"""
Database module for storing email data
Supports Google Sheets with SQLite fallback
"""

import logging
import sqlite3
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import gspread
from oauth2client.service_account import ServiceAccountCredentials

from config import config
from utils import hash_email, format_timestamp, parse_timestamp

logger = logging.getLogger(__name__)


class EmailDatabase:
    """Unified database interface for email storage"""
    
    def __init__(self):
        """Initialize database connections"""
        logger.info("Initializing email database...")
        
        self.sheets_client = None
        self.worksheet = None
        self.sheets_available = False
        
        # Initialize SQLite
        logger.debug(f"Initializing SQLite database at: {config.SQLITE_DB_PATH}")
        self._init_sqlite()
        
        # Try to initialize Google Sheets
        if config.SHEETS_ENABLED:
            try:
                logger.info("Attempting to initialize Google Sheets connection...")
                self._init_sheets()
            except Exception as e:
                logger.error(f"Failed to initialize Google Sheets: {e}")
                logger.warning("Falling back to SQLite only")
                self.sheets_available = False
        else:
            logger.info("Google Sheets is disabled. Using SQLite only.")
    
    def _init_sqlite(self):
        """Initialize SQLite database"""
        logger.debug("Creating SQLite connection and table...")
        
        try:
            conn = sqlite3.connect(config.SQLITE_DB_PATH)
            cursor = conn.cursor()
            
            # Create table if not exists
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    raw_email TEXT NOT NULL,
                    hashed_email TEXT NOT NULL,
                    UNIQUE(user_id, raw_email)
                )
            ''')
            
            # Create index for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_user_timestamp 
                ON emails(user_id, timestamp)
            ''')
            
            conn.commit()
            conn.close()
            
            logger.info("SQLite database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing SQLite database: {e}")
            raise
    
    def _init_sheets(self):
        """Initialize Google Sheets connection"""
        try:
            # Define the scope
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            logger.debug("Creating credentials from service account...")
            # Create credentials
            creds = ServiceAccountCredentials.from_json_keyfile_dict(
                config.GOOGLE_SHEETS_CREDS,
                scope
            )
            
            logger.debug("Authorizing gspread client...")
            # Authorize the client
            self.sheets_client = gspread.authorize(creds)
            
            logger.debug(f"Opening spreadsheet with ID: {config.SHEET_ID}")
            # Open the spreadsheet
            spreadsheet = self.sheets_client.open_by_key(config.SHEET_ID)
            
            # Get or create worksheet
            try:
                self.worksheet = spreadsheet.worksheet('EmailCollections')
                logger.debug("Using existing 'EmailCollections' worksheet")
            except gspread.WorksheetNotFound:
                logger.info("Creating new 'EmailCollections' worksheet")
                self.worksheet = spreadsheet.add_worksheet(
                    title='EmailCollections',
                    rows=1000,
                    cols=5
                )
                # Add header row
                self.worksheet.append_row([
                    'Timestamp',
                    'User ID',
                    'Email',
                    'Hashed Email',
                    'Status'
                ])
                logger.debug("Header row added to new worksheet")
            
            self.sheets_available = True
            logger.info("Google Sheets initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing Google Sheets: {e}")
            self.sheets_available = False
            raise
    
    async def save_email(
        self,
        user_id: int,
        email: str,
        timestamp: Optional[str] = None
    ) -> bool:
        """
        Save email to database
        
        Args:
            user_id: Telegram user ID
            email: Email address
            timestamp: ISO format timestamp (optional)
            
        Returns:
            True if saved successfully, False otherwise
        """
        if timestamp is None:
            timestamp = format_timestamp()
        
        logger.info(f"Saving email for user {user_id} at {timestamp}")
        logger.debug(f"Email (sanitized): {email[:3]}***")
        
        # Hash the email
        hashed = hash_email(email)
        
        # Save to SQLite (always)
        sqlite_success = await self._save_to_sqlite(
            user_id,
            email,
            hashed,
            timestamp
        )
        
        if not sqlite_success:
            logger.error("Failed to save to SQLite")
            return False
        
        # Save to Sheets if available
        if self.sheets_available:
            try:
                await self._save_to_sheets(user_id, email, hashed, timestamp)
            except Exception as e:
                logger.error(f"Failed to save to Google Sheets: {e}")
                logger.warning("Data saved to SQLite only")
        
        logger.info(f"Email saved successfully for user {user_id}")
        return True
    
    async def _save_to_sqlite(
        self,
        user_id: int,
        email: str,
        hashed: str,
        timestamp: str
    ) -> bool:
        """Save email to SQLite database"""
        logger.debug(f"Saving to SQLite: user={user_id}, timestamp={timestamp}")
        
        try:
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self._sqlite_insert,
                user_id,
                email,
                hashed,
                timestamp
            )
            
            logger.debug("SQLite save successful")
            return True
            
        except sqlite3.IntegrityError as e:
            logger.warning(f"Duplicate entry for user {user_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error saving to SQLite: {e}")
            return False
    
    def _sqlite_insert(
        self,
        user_id: int,
        email: str,
        hashed: str,
        timestamp: str
    ):
        """Synchronous SQLite insert"""
        conn = sqlite3.connect(config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            '''
            INSERT INTO emails (timestamp, user_id, raw_email, hashed_email)
            VALUES (?, ?, ?, ?)
            ''',
            (timestamp, user_id, email, hashed)
        )
        
        conn.commit()
        conn.close()
    
    async def _save_to_sheets(
        self,
        user_id: int,
        email: str,
        hashed: str,
        timestamp: str
    ):
        """Save email to Google Sheets"""
        logger.debug(f"Saving to Google Sheets: user={user_id}, timestamp={timestamp}")
        
        try:
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self.worksheet.append_row,
                [timestamp, user_id, email, hashed, 'active']
            )
            
            logger.debug("Google Sheets save successful")
            
        except Exception as e:
            logger.error(f"Error saving to Google Sheets: {e}")
            raise
    
    async def check_rate_limit(self, user_id: int) -> bool:
        """
        Check if user has exceeded rate limit
        
        Args:
            user_id: Telegram user ID
            
        Returns:
            True if rate limit exceeded, False otherwise
        """
        logger.debug(f"Checking rate limit for user {user_id}")
        
        try:
            # Calculate cutoff time
            cutoff_time = datetime.now() - timedelta(hours=config.RATE_LIMIT_HOURS)
            cutoff_str = format_timestamp(cutoff_time)
            
            logger.debug(f"Rate limit cutoff time: {cutoff_str}")
            
            # Query SQLite
            loop = asyncio.get_event_loop()
            count = await loop.run_in_executor(
                None,
                self._sqlite_count_recent,
                user_id,
                cutoff_str
            )
            
            rate_limit_exceeded = count > 0
            
            if rate_limit_exceeded:
                logger.info(f"Rate limit EXCEEDED for user {user_id}: {count} entries in last {config.RATE_LIMIT_HOURS}h")
            else:
                logger.debug(f"Rate limit OK for user {user_id}")
            
            return rate_limit_exceeded
            
        except Exception as e:
            logger.error(f"Error checking rate limit: {e}")
            # On error, allow the request (fail open)
            return False
    
    def _sqlite_count_recent(self, user_id: int, cutoff_str: str) -> int:
        """Count recent entries for user"""
        conn = sqlite3.connect(config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            '''
            SELECT COUNT(*) FROM emails
            WHERE user_id = ? AND timestamp > ?
            ''',
            (user_id, cutoff_str)
        )
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
    
    async def get_all_emails(self) -> List[Dict[str, any]]:
        """
        Get all emails from database
        
        Returns:
            List of email records
        """
        logger.info("Fetching all emails from database")
        
        try:
            loop = asyncio.get_event_loop()
            records = await loop.run_in_executor(
                None,
                self._sqlite_fetch_all
            )
            
            logger.info(f"Fetched {len(records)} email records")
            return records
            
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def _sqlite_fetch_all(self) -> List[Dict[str, any]]:
        """Fetch all records from SQLite"""
        conn = sqlite3.connect(config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            '''
            SELECT timestamp, user_id, raw_email, hashed_email
            FROM emails
            ORDER BY timestamp DESC
            '''
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to list of dicts
        records = []
        for row in rows:
            records.append({
                'timestamp': row[0],
                'user_id': row[1],
                'raw_email': row[2],
                'email': row[2],  # Alias for compatibility
                'hashed_email': row[3]
            })
        
        return records
    
    async def get_email_count(self) -> int:
        """
        Get total count of emails
        
        Returns:
            Total email count
        """
        logger.debug("Getting total email count")
        
        try:
            loop = asyncio.get_event_loop()
            count = await loop.run_in_executor(
                None,
                self._sqlite_count_all
            )
            
            logger.debug(f"Total email count: {count}")
            return count
            
        except Exception as e:
            logger.error(f"Error getting email count: {e}")
            return 0
    
    def _sqlite_count_all(self) -> int:
        """Count all records in SQLite"""
        conn = sqlite3.connect(config.SQLITE_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM emails')
        count = cursor.fetchone()[0]
        
        conn.close()
        return count


# Create database instance
db = EmailDatabase()
