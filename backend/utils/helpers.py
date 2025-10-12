"""
Helper utilities and common functions
"""
import json
import datetime
import logging
from typing import Any, Dict, List, Optional, Union
from decimal import Decimal

logger = logging.getLogger(__name__)

class DateTimeEncoder(json.JSONEncoder):
    """Custom JSON encoder for datetime objects"""
    
    def default(self, obj):
        if isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.isoformat()
        elif isinstance(obj, datetime.time):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

class ResponseFormatter:
    """Formats API responses consistently"""
    
    @staticmethod
    def success(data: Any = None, message: str = None) -> Dict[str, Any]:
        """
        Format success response
        
        Args:
            data: Response data
            message: Success message
            
        Returns:
            Formatted response dictionary
        """
        response = {'success': True}
        
        if data is not None:
            if isinstance(data, dict):
                response.update(data)
            else:
                response['data'] = data
        
        if message:
            response['message'] = message
        
        return response
    
    @staticmethod
    def error(message: str, code: int = 400, details: Dict[str, Any] = None) -> tuple[Dict[str, Any], int]:
        """
        Format error response
        
        Args:
            message: Error message
            code: HTTP status code
            details: Additional error details
            
        Returns:
            Tuple of (response_dict, status_code)
        """
        response = {
            'success': False,
            'error': message
        }
        
        if details:
            response['details'] = details
        
        return response, code

class DataProcessor:
    """Processes and formats data for API responses"""
    
    @staticmethod
    def format_query_results(results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format SQL query results for frontend consumption
        
        Args:
            results: Raw query results from database
            
        Returns:
            Formatted results
        """
        if not isinstance(results, dict):
            return results
        
        formatted = {
            'columns': results.get('columns', []),
            'data': results.get('data', []),
            'row_count': results.get('row_count', 0),
            'execution_time': results.get('execution_time'),
            'metadata': {
                'total_rows': results.get('row_count', 0),
                'column_count': len(results.get('columns', [])),
                'has_data': len(results.get('data', [])) > 0
            }
        }
        
        # Add data type information for each column
        if formatted['data'] and formatted['columns']:
            sample_row = formatted['data'][0]
            column_types = {}
            
            for column in formatted['columns']:
                if column in sample_row:
                    value = sample_row[column]
                    column_types[column] = DataProcessor._get_data_type(value)
            
            formatted['column_types'] = column_types
        
        return formatted
    
    @staticmethod
    def _get_data_type(value: Any) -> str:
        """Determine data type of a value"""
        if value is None:
            return 'null'
        elif isinstance(value, bool):
            return 'boolean'
        elif isinstance(value, int):
            return 'integer'
        elif isinstance(value, float):
            return 'float'
        elif isinstance(value, str):
            # Try to detect if it's a date/time string
            if DataProcessor._is_date_string(value):
                return 'date'
            elif DataProcessor._is_datetime_string(value):
                return 'datetime'
            else:
                return 'string'
        else:
            return 'unknown'
    
    @staticmethod
    def _is_date_string(value: str) -> bool:
        """Check if string looks like a date"""
        try:
            datetime.datetime.strptime(value, '%Y-%m-%d')
            return True
        except ValueError:
            return False
    
    @staticmethod
    def _is_datetime_string(value: str) -> bool:
        """Check if string looks like a datetime"""
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%S.%f'
        ]
        
        for fmt in formats:
            try:
                datetime.datetime.strptime(value, fmt)
                return True
            except ValueError:
                continue
        
        return False

class ConfigHelper:
    """Configuration helper utilities"""
    
    @staticmethod
    def get_database_url_safe(host: str, port: int, username: str, database: str = None) -> str:
        """
        Get database URL without exposing password
        
        Args:
            host: Database host
            port: Database port  
            username: Database username
            database: Database name (optional)
            
        Returns:
            Safe database URL string
        """
        if database:
            return f"mysql://{username}:***@{host}:{port}/{database}"
        else:
            return f"mysql://{username}:***@{host}:{port}"
    
    @staticmethod
    def validate_config_completeness(config_dict: Dict[str, Any], required_keys: List[str]) -> tuple[bool, List[str]]:
        """
        Validate that configuration has all required keys
        
        Args:
            config_dict: Configuration dictionary
            required_keys: List of required keys
            
        Returns:
            Tuple of (is_complete, missing_keys)
        """
        missing_keys = []
        
        for key in required_keys:
            if key not in config_dict or config_dict[key] is None or config_dict[key] == '':
                missing_keys.append(key)
        
        return len(missing_keys) == 0, missing_keys

class LoggingHelper:
    """Logging utilities"""
    
    @staticmethod
    def setup_logging(level: str = 'INFO', log_file: str = None):
        """
        Set up application logging
        
        Args:
            level: Logging level
            log_file: Optional log file path
        """
        log_level = getattr(logging, level.upper(), logging.INFO)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(log_level)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler (if specified)
        if log_file:
            try:
                file_handler = logging.FileHandler(log_file)
                file_handler.setFormatter(formatter)
                logger.addHandler(file_handler)
            except Exception as e:
                logger.warning(f"Could not set up file logging: {e}")
    
    @staticmethod
    def log_api_request(endpoint: str, method: str, params: Dict[str, Any] = None):
        """
        Log API request details
        
        Args:
            endpoint: API endpoint
            method: HTTP method
            params: Request parameters (sensitive data will be masked)
        """
        # Mask sensitive parameters
        safe_params = {}
        if params:
            for key, value in params.items():
                if any(sensitive in key.lower() for sensitive in ['password', 'key', 'secret', 'token']):
                    safe_params[key] = '***'
                else:
                    safe_params[key] = value
        
        logger.info(f"API Request: {method} {endpoint} - Params: {safe_params}")

class StringHelper:
    """String manipulation utilities"""
    
    @staticmethod
    def truncate_string(text: str, max_length: int = 100, suffix: str = '...') -> str:
        """
        Truncate string if it exceeds max length
        
        Args:
            text: String to truncate
            max_length: Maximum length
            suffix: Suffix to add when truncated
            
        Returns:
            Truncated string
        """
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def snake_to_camel(snake_str: str) -> str:
        """Convert snake_case to camelCase"""
        components = snake_str.split('_')
        return components[0] + ''.join(word.capitalize() for word in components[1:])
    
    @staticmethod
    def camel_to_snake(camel_str: str) -> str:
        """Convert camelCase to snake_case"""
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', camel_str)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

class FileHelper:
    """File operation utilities"""
    
    @staticmethod
    def safe_filename(filename: str) -> str:
        """
        Create safe filename by removing/replacing dangerous characters
        
        Args:
            filename: Original filename
            
        Returns:
            Safe filename
        """
        import re
        # Remove or replace dangerous characters
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        # Remove leading/trailing dots and spaces
        safe_name = safe_name.strip('. ')
        
        # Ensure it's not empty
        if not safe_name:
            safe_name = 'file'
        
        return safe_name
    
    @staticmethod
    def get_file_extension(filename: str) -> str:
        """Get file extension from filename"""
        import os
        return os.path.splitext(filename)[1].lower()

def format_bytes(bytes_count: int) -> str:
    """
    Format byte count as human readable string
    
    Args:
        bytes_count: Number of bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_count < 1024.0:
            return f"{bytes_count:.1f} {unit}"
        bytes_count /= 1024.0
    return f"{bytes_count:.1f} PB"

def format_duration(seconds: float) -> str:
    """
    Format duration in seconds as human readable string
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted string (e.g., "2m 30s")
    """
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"
