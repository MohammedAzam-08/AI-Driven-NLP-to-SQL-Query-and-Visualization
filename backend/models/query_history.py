"""
Query history model for storing and retrieving past queries
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime

@dataclass
class QueryHistory:
    """Query history entry model"""
    id: Optional[int]
    natural_query: str
    sql_query: str
    success: bool
    execution_time: Optional[float]
    row_count: Optional[int]
    error_message: Optional[str]
    database_name: Optional[str]
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'natural_query': self.natural_query,
            'sql_query': self.sql_query,
            'success': self.success,
            'execution_time': self.execution_time,
            'row_count': self.row_count,
            'error_message': self.error_message,
            'database_name': self.database_name,
            'timestamp': self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'QueryHistory':
        """Create from dictionary"""
        return cls(
            id=data.get('id'),
            natural_query=data['natural_query'],
            sql_query=data['sql_query'],
            success=data['success'],
            execution_time=data.get('execution_time'),
            row_count=data.get('row_count'),
            error_message=data.get('error_message'),
            database_name=data.get('database_name'),
            timestamp=datetime.fromisoformat(data['timestamp']) if isinstance(data['timestamp'], str) else data['timestamp']
        )

class QueryHistoryManager:
    """Manages query history operations"""
    
    def __init__(self, max_history_size: int = 100):
        self.max_history_size = max_history_size
    
    def add_query(self, session_history: List[Dict[str, Any]], query_entry: QueryHistory) -> List[Dict[str, Any]]:
        """
        Add query to history
        
        Args:
            session_history: Current session history
            query_entry: New query entry
            
        Returns:
            Updated history list
        """
        # Convert to dict and add to beginning of list
        history = list(session_history) if session_history else []
        history.insert(0, query_entry.to_dict())
        
        # Trim to max size
        if len(history) > self.max_history_size:
            history = history[:self.max_history_size]
        
        return history
    
    def get_recent_queries(self, session_history: List[Dict[str, Any]], limit: int = 10) -> List[QueryHistory]:
        """
        Get recent queries from history
        
        Args:
            session_history: Session history data
            limit: Maximum number of queries to return
            
        Returns:
            List of recent queries
        """
        if not session_history:
            return []
        
        recent = session_history[:limit]
        return [QueryHistory.from_dict(entry) for entry in recent]
    
    def search_history(self, session_history: List[Dict[str, Any]], search_term: str) -> List[QueryHistory]:
        """
        Search query history
        
        Args:
            session_history: Session history data
            search_term: Term to search for
            
        Returns:
            List of matching queries
        """
        if not session_history or not search_term:
            return []
        
        search_term_lower = search_term.lower()
        matches = []
        
        for entry in session_history:
            if (search_term_lower in entry['natural_query'].lower() or 
                search_term_lower in entry['sql_query'].lower()):
                matches.append(QueryHistory.from_dict(entry))
        
        return matches
    
    def get_statistics(self, session_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get query history statistics
        
        Args:
            session_history: Session history data
            
        Returns:
            Dictionary with statistics
        """
        if not session_history:
            return {
                'total_queries': 0,
                'successful_queries': 0,
                'failed_queries': 0,
                'success_rate': 0,
                'average_execution_time': 0,
                'total_rows_returned': 0
            }
        
        total = len(session_history)
        successful = sum(1 for entry in session_history if entry['success'])
        failed = total - successful
        
        # Calculate average execution time (excluding None values)
        execution_times = [entry['execution_time'] for entry in session_history if entry['execution_time'] is not None]
        avg_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        # Calculate total rows returned
        total_rows = sum(entry['row_count'] for entry in session_history if entry['row_count'] is not None)
        
        return {
            'total_queries': total,
            'successful_queries': successful,
            'failed_queries': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0,
            'average_execution_time': avg_execution_time,
            'total_rows_returned': total_rows
        }
