"""
Database configuration model
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class DatabaseConfig:
    """Database connection configuration"""
    host: str
    port: int
    username: str
    password: str
    database: Optional[str] = None
    
    def to_dict(self, include_password: bool = False) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = {
            'host': self.host,
            'port': self.port,
            'username': self.username,
            'database': self.database
        }
        
        if include_password:
            data['password'] = self.password
        else:
            data['password'] = '***' if self.password else ''
        
        return data
    
    def get_connection_string(self, include_database: bool = True) -> str:
        """Get connection string for display (without password)"""
        db_part = f"/{self.database}" if include_database and self.database else ""
        return f"mysql://{self.username}:***@{self.host}:{self.port}{db_part}"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DatabaseConfig':
        """Create from dictionary"""
        return cls(
            host=data['host'],
            port=int(data['port']),
            username=data['username'],
            password=data.get('password', ''),
            database=data.get('database')
        )
