"""
Tests for the database manager
"""
import pytest
import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.database_manager import DatabaseManager
from unittest.mock import Mock, patch, MagicMock

class TestDatabaseManager:
    """Test cases for DatabaseManager"""
    
    def setup_method(self):
        """Setup test method"""
        self.db_manager = DatabaseManager()
    
    def test_init(self):
        """Test DatabaseManager initialization"""
        assert self.db_manager.engine is None
        assert self.db_manager.metadata is None
        assert self.db_manager.current_database is None
    
    @patch('core.database_manager.create_engine')
    def test_test_connection_success(self, mock_create_engine):
        """Test successful database connection test"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_result = Mock()
        
        # Setup mock chain
        mock_create_engine.return_value = mock_engine
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_connection.execute.return_value = mock_result
        mock_result.fetchall.return_value = [('test_db',), ('another_db',)]
        
        # Test the connection
        success, databases = self.db_manager.test_connection('localhost', 3306, 'root', 'password')
        
        assert success is True
        assert 'test_db' in databases
        assert 'another_db' in databases
        assert 'information_schema' not in databases
    
    @patch('core.database_manager.create_engine')
    def test_test_connection_failure(self, mock_create_engine):
        """Test failed database connection test"""
        # Mock connection failure
        mock_create_engine.side_effect = Exception("Connection failed")
        
        # Test the connection
        success, error = self.db_manager.test_connection('localhost', 3306, 'root', 'wrong_password')
        
        assert success is False
        assert "Connection failed" in str(error)
    
    def test_get_connection_status_not_connected(self):
        """Test connection status when not connected"""
        status = self.db_manager.get_connection_status()
        
        assert status['connected'] is False
        assert status['database'] is None
        assert status['engine_url'] is None

if __name__ == '__main__':
    pytest.main([__file__])
