"""
Input validation utilities
"""
import re
from typing import Dict, Any, List, Optional, Tuple

class ValidationError(Exception):
    """Custom validation error"""
    pass

class DatabaseValidator:
    """Validates database connection parameters"""
    
    @staticmethod
    def validate_connection_params(params: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate database connection parameters
        
        Args:
            params: Dictionary with connection parameters
            
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        required_fields = ['host', 'port', 'username']
        
        # Check required fields
        for field in required_fields:
            if field not in params or not params[field]:
                return False, f"Missing required field: {field}"
        
        # Validate host
        host = params['host']
        if not isinstance(host, str) or len(host.strip()) == 0:
            return False, "Host must be a non-empty string"
        
        # Validate port
        try:
            port = int(params['port'])
            if not (1 <= port <= 65535):
                return False, "Port must be between 1 and 65535"
        except (ValueError, TypeError):
            return False, "Port must be a valid integer"
        
        # Validate username
        username = params['username']
        if not isinstance(username, str) or len(username.strip()) == 0:
            return False, "Username must be a non-empty string"
        
        # Password is optional but if provided, should be string
        if 'password' in params and params['password'] is not None:
            if not isinstance(params['password'], str):
                return False, "Password must be a string"
        
        # Database name is optional but if provided, should be valid
        if 'database' in params and params['database']:
            if not DatabaseValidator.is_valid_database_name(params['database']):
                return False, "Invalid database name format"
        
        return True, None
    
    @staticmethod
    def is_valid_database_name(name: str) -> bool:
        """Check if database name is valid"""
        if not isinstance(name, str):
            return False
        
        # MySQL database name rules
        if len(name) == 0 or len(name) > 64:
            return False
        
        # Should contain only alphanumeric, underscore, and dollar sign
        pattern = r'^[a-zA-Z0-9_$]+$'
        return bool(re.match(pattern, name))

class QueryValidator:
    """Validates SQL queries and natural language input"""
    
    # Dangerous SQL keywords that should be restricted
    DANGEROUS_KEYWORDS = [
        'DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 
        'INSERT', 'UPDATE', 'GRANT', 'REVOKE', 'REPLACE'
    ]
    
    # Safe SQL keywords for read operations
    SAFE_KEYWORDS = [
        'SELECT', 'FROM', 'WHERE', 'JOIN', 'INNER', 'LEFT', 'RIGHT',
        'ORDER', 'GROUP', 'HAVING', 'LIMIT', 'OFFSET', 'AS', 'ON',
        'AND', 'OR', 'NOT', 'IN', 'LIKE', 'BETWEEN', 'IS', 'NULL'
    ]
    
    @staticmethod
    def validate_natural_language_query(query: str) -> Tuple[bool, Optional[str]]:
        """
        Validate natural language query
        
        Args:
            query: Natural language query string
            
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        if not isinstance(query, str):
            return False, "Query must be a string"
        
        query = query.strip()
        
        if len(query) == 0:
            return False, "Query cannot be empty"
        
        if len(query) < 3:
            return False, "Query is too short (minimum 3 characters)"
        
        if len(query) > 1000:
            return False, "Query is too long (maximum 1000 characters)"
        
        # Check for potential SQL injection patterns
        suspicious_patterns = [
            r';.*--',  # SQL injection comment
            r'union\s+select',  # Union-based injection
            r'or\s+1\s*=\s*1',  # Boolean-based injection
            r'sleep\s*\(',  # Time-based injection
            r'benchmark\s*\(',  # Benchmark function
        ]
        
        query_lower = query.lower()
        for pattern in suspicious_patterns:
            if re.search(pattern, query_lower):
                return False, "Query contains suspicious SQL patterns"
        
        return True, None
    
    @staticmethod
    def validate_sql_query(query: str, allow_modifications: bool = False) -> Tuple[bool, Optional[str]]:
        """
        Validate SQL query for safety
        
        Args:
            query: SQL query string
            allow_modifications: Whether to allow modification queries
            
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        if not isinstance(query, str):
            return False, "Query must be a string"
        
        query = query.strip()
        
        if len(query) == 0:
            return False, "Query cannot be empty"
        
        # Remove comments and normalize whitespace
        query_cleaned = re.sub(r'--.*$', '', query, flags=re.MULTILINE)
        query_cleaned = re.sub(r'/\*.*?\*/', '', query_cleaned, flags=re.DOTALL)
        query_cleaned = ' '.join(query_cleaned.split())
        
        if not allow_modifications:
            # Check for dangerous keywords
            query_upper = query_cleaned.upper()
            for keyword in QueryValidator.DANGEROUS_KEYWORDS:
                if re.search(r'\b' + keyword + r'\b', query_upper):
                    return False, f"Dangerous operation not allowed: {keyword}"
        
        # Basic syntax validation
        if not query_cleaned.upper().strip().startswith(('SELECT', 'EXPLAIN', 'DESCRIBE', 'SHOW')):
            if not allow_modifications:
                return False, "Only SELECT, EXPLAIN, DESCRIBE, and SHOW queries are allowed"
        
        return True, None
    
    @staticmethod
    def sanitize_input(input_string: str) -> str:
        """
        Sanitize user input to prevent basic injection attacks
        
        Args:
            input_string: Input string to sanitize
            
        Returns:
            Sanitized string
        """
        if not isinstance(input_string, str):
            return str(input_string)
        
        # Remove null bytes
        sanitized = input_string.replace('\x00', '')
        
        # Normalize whitespace
        sanitized = ' '.join(sanitized.split())
        
        # Trim to reasonable length
        sanitized = sanitized[:1000]
        
        return sanitized.strip()

class APIValidator:
    """Validates API keys and configuration"""
    
    @staticmethod
    def validate_gemini_api_key(api_key: str) -> Tuple[bool, Optional[str]]:
        """
        Validate Google Gemini API key format
        
        Args:
            api_key: API key string
            
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        if not isinstance(api_key, str):
            return False, "API key must be a string"
        
        api_key = api_key.strip()
        
        if len(api_key) == 0:
            return False, "API key cannot be empty"
        
        # Google API keys typically start with 'AIza' and are 39 characters long
        if not api_key.startswith('AIza'):
            return False, "Invalid API key format (should start with 'AIza')"
        
        if len(api_key) != 39:
            return False, f"Invalid API key length (expected 39 characters, got {len(api_key)})"
        
        # Should contain only alphanumeric characters, hyphens, and underscores
        if not re.match(r'^[a-zA-Z0-9_-]+$', api_key):
            return False, "API key contains invalid characters"
        
        return True, None

class SchemaValidator:
    """Validates database schema information"""
    
    @staticmethod
    def validate_schema_info(schema_info: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate schema information structure
        
        Args:
            schema_info: Schema information dictionary
            
        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        if not isinstance(schema_info, dict):
            return False, "Schema info must be a dictionary"
        
        # Check for required fields
        if 'tables' not in schema_info:
            return False, "Schema info must contain 'tables' field"
        
        tables = schema_info['tables']
        if not isinstance(tables, dict):
            return False, "'tables' must be a dictionary"
        
        # Validate each table
        for table_name, table_info in tables.items():
            if not isinstance(table_name, str) or len(table_name.strip()) == 0:
                return False, f"Invalid table name: {table_name}"
            
            if not isinstance(table_info, dict):
                return False, f"Table info for '{table_name}' must be a dictionary"
            
            if 'columns' not in table_info:
                return False, f"Table '{table_name}' must have 'columns' field"
            
            columns = table_info['columns']
            if not isinstance(columns, list):
                return False, f"Columns for table '{table_name}' must be a list"
            
            # Validate each column
            for column in columns:
                if not isinstance(column, dict):
                    return False, f"Column info in table '{table_name}' must be a dictionary"
                
                required_column_fields = ['name', 'type']
                for field in required_column_fields:
                    if field not in column:
                        return False, f"Column in table '{table_name}' missing required field: {field}"
        
        return True, None
