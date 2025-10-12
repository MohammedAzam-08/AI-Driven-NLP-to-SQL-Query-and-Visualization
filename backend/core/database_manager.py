"""
Database Manager Module
Handles database connections, schema detection, and query execution
"""
from sqlalchemy import create_engine, text, MetaData, inspect
from sqlalchemy.exc import SQLAlchemyError
import logging
from typing import Tuple, List, Dict, Any, Optional
from ..config import Config

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.engine = None
        self.metadata = None
        self.current_database = None
    
    def test_connection(self, host: str, port: int, username: str, password: str) -> Tuple[bool, Any]:
        """
        Test database connection and return available databases
        
        Args:
            host: Database host
            port: Database port
            username: Database username
            password: Database password
            
        Returns:
            Tuple of (success: bool, result: List[str] or error message)
        """
        try:
            connection_url = Config.get_database_url(host, port, username, password)
            engine = create_engine(connection_url)
            
            with engine.connect() as conn:
                # Test connection
                conn.execute(text("SELECT 1"))
                
                # Get available databases
                result = conn.execute(text("SHOW DATABASES"))
                databases = [
                    row[0] for row in result 
                    if row[0] not in ['information_schema', 'performance_schema', 'mysql', 'sys']
                ]
                
                logger.info(f"Successfully connected to database. Found {len(databases)} user databases")
                return True, databases
                
        except SQLAlchemyError as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False, str(e)
        except Exception as e:
            logger.error(f"Unexpected error during connection test: {str(e)}")
            return False, f"Unexpected error: {str(e)}"
    
    def connect_to_database(self, host: str, port: int, username: str, password: str, database: str) -> bool:
        """
        Connect to a specific database
        
        Args:
            host: Database host
            port: Database port
            username: Database username
            password: Database password
            database: Database name
            
        Returns:
            bool: True if connection successful
        """
        try:
            connection_url = Config.get_database_url(host, port, username, password, database)
            self.engine = create_engine(connection_url)
            
            # Test the connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                
            self.current_database = database
            self.metadata = MetaData()
            logger.info(f"Successfully connected to database: {database}")
            return True
            
        except SQLAlchemyError as e:
            logger.error(f"Failed to connect to database {database}: {str(e)}")
            self.engine = None
            self.metadata = None
            self.current_database = None
            return False
    
    def get_schema_info(self) -> Dict[str, Any]:
        """
        Get database schema information including tables, columns, and relationships
        
        Returns:
            Dict containing schema information
        """
        if not self.engine:
            raise ValueError("No active database connection")
        
        try:
            inspector = inspect(self.engine)
            schema_info = {
                'database_name': self.current_database,
                'tables': {}
            }
            
            # Get all tables
            table_names = inspector.get_table_names()
            
            for table_name in table_names:
                table_info = {
                    'columns': [],
                    'primary_keys': [],
                    'foreign_keys': []
                }
                
                # Get columns
                columns = inspector.get_columns(table_name)
                for column in columns:
                    table_info['columns'].append({
                        'name': column['name'],
                        'type': str(column['type']),
                        'nullable': column['nullable'],
                        'default': column.get('default')
                    })
                
                # Get primary keys
                pk_constraint = inspector.get_pk_constraint(table_name)
                if pk_constraint:
                    table_info['primary_keys'] = pk_constraint['constrained_columns']
                
                # Get foreign keys
                fk_constraints = inspector.get_foreign_keys(table_name)
                for fk in fk_constraints:
                    table_info['foreign_keys'].append({
                        'columns': fk['constrained_columns'],
                        'referred_table': fk['referred_table'],
                        'referred_columns': fk['referred_columns']
                    })
                
                schema_info['tables'][table_name] = table_info
            
            logger.info(f"Retrieved schema info for {len(table_names)} tables")
            return schema_info
            
        except SQLAlchemyError as e:
            logger.error(f"Failed to get schema info: {str(e)}")
            raise
    
    def execute_query(self, sql_query: str) -> Tuple[bool, Any]:
        """
        Execute SQL query and return results
        
        Args:
            sql_query: SQL query to execute
            
        Returns:
            Tuple of (success: bool, result: List[Dict] or error message)
        """
        if not self.engine:
            return False, "No active database connection"
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query))
                
                # Handle SELECT queries
                if result.returns_rows:
                    columns = list(result.keys())
                    rows = result.fetchall()
                    
                    # Convert to list of dictionaries
                    data = []
                    for row in rows:
                        row_dict = {}
                        for i, column in enumerate(columns):
                            row_dict[column] = row[i]
                        data.append(row_dict)
                    
                    logger.info(f"Query executed successfully. Returned {len(data)} rows")
                    return True, {
                        'columns': columns,
                        'data': data,
                        'row_count': len(data)
                    }
                else:
                    # Handle non-SELECT queries (INSERT, UPDATE, DELETE)
                    affected_rows = result.rowcount
                    logger.info(f"Query executed successfully. Affected {affected_rows} rows")
                    return True, {
                        'message': f"Query executed successfully. Affected {affected_rows} rows",
                        'affected_rows': affected_rows
                    }
                    
        except SQLAlchemyError as e:
            logger.error(f"Query execution failed: {str(e)}")
            return False, str(e)
        except Exception as e:
            logger.error(f"Unexpected error during query execution: {str(e)}")
            return False, f"Unexpected error: {str(e)}"
    
    def get_connection_status(self) -> Dict[str, Any]:
        """
        Get current connection status
        
        Returns:
            Dict with connection information
        """
        if self.engine:
            return {
                'connected': True,
                'database': self.current_database,
                'engine_url': str(self.engine.url).replace(str(self.engine.url.password), '***')
            }
        else:
            return {
                'connected': False,
                'database': None,
                'engine_url': None
            }
    
    def close_connection(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            self.engine = None
            self.metadata = None
            self.current_database = None
            logger.info("Database connection closed")
