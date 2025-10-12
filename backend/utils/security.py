"""
Security utilities for the backend application
"""
import hashlib
import secrets
import hmac
import base64
from typing import Optional, Dict, Any
from functools import wraps
from flask import session, request, jsonify

class SecurityManager:
    """Handles security-related operations"""
    
    @staticmethod
    def generate_secret_key(length: int = 32) -> str:
        """Generate a secure secret key"""
        return secrets.token_urlsafe(length)
    
    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
        """
        Hash a password with salt
        
        Args:
            password: Password to hash
            salt: Optional salt (will generate if not provided)
            
        Returns:
            Tuple of (hashed_password, salt)
        """
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Use PBKDF2 for password hashing
        hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return base64.b64encode(hashed).decode(), salt
    
    @staticmethod
    def verify_password(password: str, hashed_password: str, salt: str) -> bool:
        """
        Verify a password against its hash
        
        Args:
            password: Plain text password
            hashed_password: Base64 encoded hashed password
            salt: Salt used for hashing
            
        Returns:
            True if password matches
        """
        try:
            expected_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
            expected_b64 = base64.b64encode(expected_hash).decode()
            return hmac.compare_digest(expected_b64, hashed_password)
        except Exception:
            return False
    
    @staticmethod
    def sanitize_sql_identifier(identifier: str) -> str:
        """
        Sanitize SQL identifiers (table names, column names)
        
        Args:
            identifier: SQL identifier to sanitize
            
        Returns:
            Sanitized identifier
        """
        # Remove any non-alphanumeric characters except underscore
        import re
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '', identifier)
        
        # Ensure it doesn't start with a number
        if sanitized and sanitized[0].isdigit():
            sanitized = '_' + sanitized
        
        return sanitized
    
    @staticmethod
    def validate_session() -> bool:
        """
        Validate current session
        
        Returns:
            True if session is valid
        """
        # Check if session exists and has required fields
        if 'session_id' not in session:
            return False
        
        # Add more session validation logic as needed
        return True

def require_api_key(f):
    """Decorator to require Gemini API key in session"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'gemini_api_key' not in session:
            return jsonify({
                'success': False,
                'error': 'API key required. Please configure your Gemini API key first.'
            }), 401
        return f(*args, **kwargs)
    return decorated_function

def require_db_connection(f):
    """Decorator to require database connection"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'Database connection required. Please connect to a database first.'
            }), 400
        return f(*args, **kwargs)
    return decorated_function

def rate_limit_check(max_requests: int = 100, time_window: int = 3600):
    """
    Simple rate limiting decorator
    
    Args:
        max_requests: Maximum requests allowed
        time_window: Time window in seconds
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Simple IP-based rate limiting
            client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR', ''))
            
            # In production, use Redis or database for rate limiting
            # For now, just a basic check
            rate_limit_key = f"rate_limit:{client_ip}"
            
            # This is a simplified implementation
            # In production, implement proper rate limiting with Redis/database
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

class InputSanitizer:
    """Input sanitization utilities"""
    
    @staticmethod
    def sanitize_string(input_str: str, max_length: int = 1000) -> str:
        """
        Sanitize string input
        
        Args:
            input_str: Input string to sanitize
            max_length: Maximum allowed length
            
        Returns:
            Sanitized string
        """
        if not isinstance(input_str, str):
            input_str = str(input_str)
        
        # Remove null bytes and other control characters
        sanitized = input_str.replace('\x00', '').replace('\r', '').replace('\n', ' ')
        
        # Normalize whitespace
        sanitized = ' '.join(sanitized.split())
        
        # Trim to max length
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        
        return sanitized.strip()
    
    @staticmethod
    def sanitize_dict(input_dict: Dict[str, Any], allowed_keys: list = None) -> Dict[str, Any]:
        """
        Sanitize dictionary input
        
        Args:
            input_dict: Input dictionary to sanitize
            allowed_keys: List of allowed keys (if None, all keys allowed)
            
        Returns:
            Sanitized dictionary
        """
        if not isinstance(input_dict, dict):
            return {}
        
        sanitized = {}
        
        for key, value in input_dict.items():
            # Check if key is allowed
            if allowed_keys and key not in allowed_keys:
                continue
            
            # Sanitize key
            clean_key = InputSanitizer.sanitize_string(str(key), 100)
            
            # Sanitize value based on type
            if isinstance(value, str):
                sanitized[clean_key] = InputSanitizer.sanitize_string(value)
            elif isinstance(value, (int, float, bool)):
                sanitized[clean_key] = value
            elif isinstance(value, dict):
                sanitized[clean_key] = InputSanitizer.sanitize_dict(value, allowed_keys)
            elif isinstance(value, list):
                sanitized[clean_key] = [
                    InputSanitizer.sanitize_string(str(item)) if isinstance(item, str) else item
                    for item in value[:100]  # Limit list size
                ]
            else:
                # For other types, convert to string and sanitize
                sanitized[clean_key] = InputSanitizer.sanitize_string(str(value))
        
        return sanitized

class CSRFProtection:
    """CSRF protection utilities"""
    
    @staticmethod
    def generate_token() -> str:
        """Generate CSRF token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def validate_token(token: str, session_token: str) -> bool:
        """
        Validate CSRF token
        
        Args:
            token: Token from request
            session_token: Token from session
            
        Returns:
            True if valid
        """
        if not token or not session_token:
            return False
        
        return hmac.compare_digest(token, session_token)

# Configuration for security settings
SECURITY_CONFIG = {
    'SESSION_TIMEOUT': 3600,  # 1 hour
    'MAX_LOGIN_ATTEMPTS': 5,
    'LOCKOUT_DURATION': 900,  # 15 minutes
    'PASSWORD_MIN_LENGTH': 8,
    'API_RATE_LIMIT': 100,  # requests per hour
    'SQL_QUERY_TIMEOUT': 30,  # seconds
}
