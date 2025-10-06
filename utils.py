"""
Utility functions for email validation, hashing, and export
"""

import re
import csv
import logging
from datetime import datetime
from typing import List, Dict, Optional
import bcrypt
from io import StringIO

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """
    Validate email format using regex
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email is valid, False otherwise
    """
    logger.debug(f"Validating email format for: {email[:3]}***")  # Debug: partial email for privacy
    
    # Email validation regex pattern
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    
    try:
        # Basic format validation
        if not re.match(pattern, email):
            logger.debug("Email failed regex validation")
            return False
        
        # Additional checks
        # Check email length (RFC 5321: max 254 characters)
        if len(email) > 254:
            logger.debug("Email too long (>254 characters)")
            return False
        
        # Check local part and domain part lengths
        local_part, domain_part = email.rsplit('@', 1)
        
        if len(local_part) > 64:
            logger.debug("Email local part too long (>64 characters)")
            return False
        
        if len(domain_part) > 253:
            logger.debug("Email domain part too long (>253 characters)")
            return False
        
        # Check for consecutive dots
        if '..' in email:
            logger.debug("Email contains consecutive dots")
            return False
        
        # Check if starts or ends with dot
        if local_part.startswith('.') or local_part.endswith('.'):
            logger.debug("Email local part starts or ends with dot")
            return False
        
        logger.info(f"Email validation successful for: {email[:3]}***@{domain_part}")
        return True
        
    except Exception as e:
        logger.error(f"Error during email validation: {e}")
        return False


def hash_email(email: str) -> str:
    """
    Hash email address using bcrypt for privacy
    
    Args:
        email: Email address to hash
        
    Returns:
        Hashed email string
    """
    logger.debug(f"Hashing email: {email[:3]}***")
    
    try:
        # Convert email to lowercase for consistency
        normalized_email = email.lower().strip()
        
        # Generate salt and hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(normalized_email.encode('utf-8'), salt)
        
        # Decode to string for storage
        hashed_str = hashed.decode('utf-8')
        
        logger.debug(f"Email hashed successfully: {hashed_str[:20]}...")
        return hashed_str
        
    except Exception as e:
        logger.error(f"Error during email hashing: {e}")
        raise


def verify_email_hash(email: str, hashed: str) -> bool:
    """
    Verify if email matches the hash
    
    Args:
        email: Plain email address
        hashed: Hashed email to compare against
        
    Returns:
        True if email matches hash, False otherwise
    """
    logger.debug("Verifying email hash")
    
    try:
        normalized_email = email.lower().strip()
        result = bcrypt.checkpw(
            normalized_email.encode('utf-8'),
            hashed.encode('utf-8')
        )
        logger.debug(f"Hash verification result: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error during hash verification: {e}")
        return False


def anonymize_user_id(user_id: int) -> str:
    """
    Create anonymized user identifier
    
    Args:
        user_id: Telegram user ID
        
    Returns:
        Anonymized user ID string
    """
    logger.debug(f"Anonymizing user ID: {user_id}")
    
    try:
        # Hash the user ID for anonymization
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(str(user_id).encode('utf-8'), salt)
        anonymized = hashed.decode('utf-8')
        
        logger.debug(f"User ID anonymized: {anonymized[:20]}...")
        return anonymized
        
    except Exception as e:
        logger.error(f"Error during user ID anonymization: {e}")
        raise


def generate_csv_from_data(
    data: List[Dict[str, any]],
    include_raw_emails: bool = True,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> StringIO:
    """
    Generate CSV file from email data
    
    Args:
        data: List of dictionaries containing email records
        include_raw_emails: Whether to include raw email addresses
        start_date: Filter by start date (optional)
        end_date: Filter by end date (optional)
        
    Returns:
        StringIO object containing CSV data
    """
    logger.info(f"Generating CSV export for {len(data)} records")
    logger.debug(f"Filters - Include raw emails: {include_raw_emails}, Start: {start_date}, End: {end_date}")
    
    try:
        # Filter data by date if specified
        filtered_data = data
        
        if start_date or end_date:
            filtered_data = []
            for record in data:
                record_date = datetime.fromisoformat(record['timestamp'])
                
                if start_date and record_date < start_date:
                    continue
                if end_date and record_date > end_date:
                    continue
                    
                filtered_data.append(record)
            
            logger.debug(f"Filtered to {len(filtered_data)} records based on date range")
        
        # Create CSV in memory
        output = StringIO()
        
        # Define fields based on privacy settings
        if include_raw_emails:
            fieldnames = ['timestamp', 'user_id', 'email', 'hashed_email']
        else:
            fieldnames = ['timestamp', 'user_id', 'hashed_email']
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        # Write records
        for record in filtered_data:
            row = {
                'timestamp': record['timestamp'],
                'user_id': record['user_id']
            }
            
            if include_raw_emails:
                row['email'] = record.get('raw_email', record.get('email', ''))
            
            row['hashed_email'] = record['hashed_email']
            
            writer.writerow(row)
        
        logger.info(f"CSV export generated successfully with {len(filtered_data)} records")
        
        # Reset pointer to beginning
        output.seek(0)
        return output
        
    except Exception as e:
        logger.error(f"Error generating CSV export: {e}")
        raise


def sanitize_for_logging(email: str) -> str:
    """
    Sanitize email for safe logging (privacy-preserving)
    
    Args:
        email: Email address to sanitize
        
    Returns:
        Partially masked email for logging
    """
    try:
        if '@' in email:
            local, domain = email.split('@', 1)
            # Show first 2 characters of local part and domain
            if len(local) > 2:
                sanitized = f"{local[:2]}***@{domain}"
            else:
                sanitized = f"{local[0]}***@{domain}"
            return sanitized
        else:
            # If no @ symbol, just show first 3 chars
            return f"{email[:3]}***"
    except Exception:
        return "***"


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """
    Format timestamp in ISO format
    
    Args:
        dt: Datetime object (defaults to now)
        
    Returns:
        ISO formatted timestamp string
    """
    if dt is None:
        dt = datetime.now()
    
    return dt.isoformat()


def parse_timestamp(timestamp_str: str) -> datetime:
    """
    Parse ISO format timestamp string
    
    Args:
        timestamp_str: ISO format timestamp
        
    Returns:
        Datetime object
    """
    try:
        return datetime.fromisoformat(timestamp_str)
    except ValueError as e:
        logger.error(f"Error parsing timestamp '{timestamp_str}': {e}")
        raise
