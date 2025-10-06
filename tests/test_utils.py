"""
Unit tests for utility functions
"""

import pytest
from datetime import datetime
from io import StringIO

from utils import (
    validate_email,
    hash_email,
    verify_email_hash,
    anonymize_user_id,
    generate_csv_from_data,
    sanitize_for_logging,
    format_timestamp,
    parse_timestamp
)


class TestEmailValidation:
    """Test email validation function"""
    
    def test_valid_email_simple(self):
        """Test simple valid email"""
        assert validate_email("test@example.com") == True
    
    def test_valid_email_with_numbers(self):
        """Test valid email with numbers"""
        assert validate_email("user123@test123.com") == True
    
    def test_valid_email_with_dots(self):
        """Test valid email with dots"""
        assert validate_email("first.last@example.com") == True
    
    def test_valid_email_with_plus(self):
        """Test valid email with plus sign"""
        assert validate_email("user+tag@example.com") == True
    
    def test_valid_email_with_underscore(self):
        """Test valid email with underscore"""
        assert validate_email("user_name@example.com") == True
    
    def test_valid_email_with_hyphen(self):
        """Test valid email with hyphen in domain"""
        assert validate_email("user@test-domain.com") == True
    
    def test_valid_email_subdomain(self):
        """Test valid email with subdomain"""
        assert validate_email("user@mail.example.com") == True
    
    def test_invalid_email_no_at(self):
        """Test invalid email without @ symbol"""
        assert validate_email("userexample.com") == False
    
    def test_invalid_email_no_domain(self):
        """Test invalid email without domain"""
        assert validate_email("user@") == False
    
    def test_invalid_email_no_local(self):
        """Test invalid email without local part"""
        assert validate_email("@example.com") == False
    
    def test_invalid_email_spaces(self):
        """Test invalid email with spaces"""
        assert validate_email("user name@example.com") == False
    
    def test_invalid_email_double_at(self):
        """Test invalid email with double @"""
        assert validate_email("user@@example.com") == False
    
    def test_invalid_email_consecutive_dots(self):
        """Test invalid email with consecutive dots"""
        assert validate_email("user..name@example.com") == False
    
    def test_invalid_email_starts_with_dot(self):
        """Test invalid email starting with dot"""
        assert validate_email(".user@example.com") == False
    
    def test_invalid_email_ends_with_dot(self):
        """Test invalid email ending with dot"""
        assert validate_email("user.@example.com") == False
    
    def test_invalid_email_no_tld(self):
        """Test invalid email without TLD"""
        assert validate_email("user@domain") == False
    
    def test_invalid_email_too_long(self):
        """Test invalid email that's too long"""
        long_email = "a" * 250 + "@example.com"
        assert validate_email(long_email) == False
    
    def test_invalid_email_local_too_long(self):
        """Test invalid email with local part too long"""
        long_local = "a" * 65 + "@example.com"
        assert validate_email(long_local) == False


class TestEmailHashing:
    """Test email hashing functions"""
    
    def test_hash_email(self):
        """Test email hashing"""
        email = "test@example.com"
        hashed = hash_email(email)
        
        # Check that hash is returned and is a string
        assert isinstance(hashed, str)
        assert len(hashed) > 0
        
        # Check that hash is not the same as original
        assert hashed != email
    
    def test_hash_email_consistency(self):
        """Test that same email produces different hashes (due to salt)"""
        email = "test@example.com"
        hash1 = hash_email(email)
        hash2 = hash_email(email)
        
        # Hashes should be different due to different salts
        assert hash1 != hash2
    
    def test_hash_email_normalization(self):
        """Test that emails are normalized before hashing"""
        email1 = "Test@Example.com"
        email2 = "test@example.com"
        
        hash1 = hash_email(email1)
        hash2 = hash_email(email2)
        
        # Both should verify against lowercase version
        assert verify_email_hash("test@example.com", hash1)
        assert verify_email_hash("test@example.com", hash2)
    
    def test_verify_email_hash_correct(self):
        """Test verifying correct email hash"""
        email = "test@example.com"
        hashed = hash_email(email)
        
        assert verify_email_hash(email, hashed) == True
    
    def test_verify_email_hash_incorrect(self):
        """Test verifying incorrect email hash"""
        email1 = "test@example.com"
        email2 = "wrong@example.com"
        
        hashed = hash_email(email1)
        
        assert verify_email_hash(email2, hashed) == False
    
    def test_verify_email_hash_case_insensitive(self):
        """Test that hash verification is case insensitive"""
        email = "test@example.com"
        hashed = hash_email(email)
        
        assert verify_email_hash("TEST@EXAMPLE.COM", hashed) == True
        assert verify_email_hash("Test@Example.Com", hashed) == True


class TestAnonymization:
    """Test anonymization functions"""
    
    def test_anonymize_user_id(self):
        """Test user ID anonymization"""
        user_id = 123456789
        anonymized = anonymize_user_id(user_id)
        
        # Check that anonymized ID is returned
        assert isinstance(anonymized, str)
        assert len(anonymized) > 0
        
        # Check that it's not the same as original
        assert anonymized != str(user_id)
    
    def test_anonymize_different_ids(self):
        """Test that different IDs produce different hashes"""
        user_id1 = 123456789
        user_id2 = 987654321
        
        anon1 = anonymize_user_id(user_id1)
        anon2 = anonymize_user_id(user_id2)
        
        assert anon1 != anon2


class TestCSVGeneration:
    """Test CSV generation function"""
    
    def test_generate_csv_basic(self):
        """Test basic CSV generation"""
        data = [
            {
                'timestamp': '2024-01-01T12:00:00',
                'user_id': 12345,
                'raw_email': 'test@example.com',
                'hashed_email': 'hashed123'
            }
        ]
        
        csv_output = generate_csv_from_data(data)
        content = csv_output.getvalue()
        
        # Check that CSV contains expected data
        assert 'timestamp' in content
        assert 'user_id' in content
        assert 'email' in content
        assert 'hashed_email' in content
        assert 'test@example.com' in content
    
    def test_generate_csv_no_raw_emails(self):
        """Test CSV generation without raw emails"""
        data = [
            {
                'timestamp': '2024-01-01T12:00:00',
                'user_id': 12345,
                'raw_email': 'test@example.com',
                'hashed_email': 'hashed123'
            }
        ]
        
        csv_output = generate_csv_from_data(data, include_raw_emails=False)
        content = csv_output.getvalue()
        
        # Check that raw email is NOT in CSV
        assert 'test@example.com' not in content
        assert 'hashed_email' in content
    
    def test_generate_csv_empty_data(self):
        """Test CSV generation with empty data"""
        data = []
        
        csv_output = generate_csv_from_data(data)
        content = csv_output.getvalue()
        
        # Should still have header
        assert 'timestamp' in content


class TestLoggingUtils:
    """Test logging utility functions"""
    
    def test_sanitize_for_logging(self):
        """Test email sanitization for logging"""
        email = "testuser@example.com"
        sanitized = sanitize_for_logging(email)
        
        # Should show partial email
        assert 'te***@example.com' == sanitized
    
    def test_sanitize_for_logging_short_email(self):
        """Test sanitization of short email"""
        email = "a@example.com"
        sanitized = sanitize_for_logging(email)
        
        assert 'a***@example.com' == sanitized
    
    def test_sanitize_for_logging_no_at(self):
        """Test sanitization of string without @"""
        text = "notanemail"
        sanitized = sanitize_for_logging(text)
        
        assert sanitized == "not***"


class TestTimestampUtils:
    """Test timestamp utility functions"""
    
    def test_format_timestamp(self):
        """Test timestamp formatting"""
        dt = datetime(2024, 1, 1, 12, 0, 0)
        formatted = format_timestamp(dt)
        
        # Check ISO format
        assert '2024-01-01' in formatted
        assert '12:00:00' in formatted
    
    def test_format_timestamp_none(self):
        """Test formatting timestamp with None (should use current time)"""
        formatted = format_timestamp(None)
        
        # Should return a string
        assert isinstance(formatted, str)
        assert len(formatted) > 0
    
    def test_parse_timestamp(self):
        """Test timestamp parsing"""
        timestamp_str = '2024-01-01T12:00:00'
        dt = parse_timestamp(timestamp_str)
        
        assert isinstance(dt, datetime)
        assert dt.year == 2024
        assert dt.month == 1
        assert dt.day == 1
        assert dt.hour == 12
    
    def test_timestamp_round_trip(self):
        """Test format and parse round trip"""
        original_dt = datetime(2024, 1, 1, 12, 0, 0)
        formatted = format_timestamp(original_dt)
        parsed = parse_timestamp(formatted)
        
        # Should be able to round trip
        assert parsed.year == original_dt.year
        assert parsed.month == original_dt.month
        assert parsed.day == original_dt.day


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
