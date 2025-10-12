"""
Backend API Routes - Database Operations
"""
from flask import Blueprint, request, jsonify, session
from ..core.database_manager import DatabaseManager
import logging

logger = logging.getLogger(__name__)

# Create blueprint
database_bp = Blueprint('database', __name__, url_prefix='/api/database')

# Initialize database manager
db_manager = DatabaseManager()

@database_bp.route('/test-connection', methods=['POST'])
def test_connection():
    """Test database connection"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['host', 'port', 'username', 'password']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'error': 'Missing required fields: host, port, username, password'
            }), 400
        
        host = data['host']
        port = int(data['port'])
        username = data['username']
        password = data['password']
        
        # Test connection
        success, result = db_manager.test_connection(host, port, username, password)
        
        if success:
            # Store connection details in session (without password)
            session['db_host'] = host
            session['db_port'] = port
            session['db_username'] = username
            # Don't store password in session for security
            
            return jsonify({
                'success': True,
                'databases': result,
                'message': 'Connection successful'
            })
        else:
            return jsonify({
                'success': False,
                'error': result
            }), 400
            
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': f'Invalid port number: {str(e)}'
        }), 400
    except Exception as e:
        logger.error(f"Database connection test failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@database_bp.route('/connect', methods=['POST'])
def connect_database():
    """Connect to specific database"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['host', 'port', 'username', 'password', 'database']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
        
        host = data['host']
        port = int(data['port'])
        username = data['username']
        password = data['password']
        database = data['database']
        
        # Connect to database
        success = db_manager.connect_to_database(host, port, username, password, database)
        
        if success:
            # Store connection details in session
            session['db_host'] = host
            session['db_port'] = port
            session['db_username'] = username
            session['db_name'] = database
            session['db_connected'] = True
            
            return jsonify({
                'success': True,
                'message': f'Successfully connected to database: {database}',
                'database': database
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to connect to database'
            }), 400
            
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': f'Invalid port number: {str(e)}'
        }), 400
    except Exception as e:
        logger.error(f"Database connection failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@database_bp.route('/schema', methods=['GET'])
def get_schema():
    """Get database schema information"""
    try:
        # Check if connected to database
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        # Get schema information
        schema_info = db_manager.get_schema_info()
        
        return jsonify({
            'success': True,
            'schema': schema_info
        })
        
    except Exception as e:
        logger.error(f"Failed to get schema: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to retrieve database schema'
        }), 500

@database_bp.route('/execute', methods=['POST'])
def execute_query():
    """Execute SQL query"""
    try:
        data = request.get_json()
        
        if 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing query parameter'
            }), 400
        
        # Check if connected to database
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        sql_query = data['query']
        
        # Execute query
        success, result = db_manager.execute_query(sql_query)
        
        if success:
            return jsonify({
                'success': True,
                'result': result
            })
        else:
            return jsonify({
                'success': False,
                'error': result
            }), 400
            
    except Exception as e:
        logger.error(f"Query execution failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Query execution failed'
        }), 500

@database_bp.route('/status', methods=['GET'])
def get_connection_status():
    """Get current database connection status"""
    try:
        status = db_manager.get_connection_status()
        
        # Add session information
        status.update({
            'session_connected': session.get('db_connected', False),
            'session_database': session.get('db_name'),
            'session_host': session.get('db_host'),
            'session_port': session.get('db_port'),
            'session_username': session.get('db_username')
        })
        
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        logger.error(f"Failed to get connection status: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to get connection status'
        }), 500

@database_bp.route('/disconnect', methods=['POST'])
def disconnect_database():
    """Disconnect from database"""
    try:
        # Close database connection
        db_manager.close_connection()
        
        # Clear session data
        session.pop('db_host', None)
        session.pop('db_port', None)
        session.pop('db_username', None)
        session.pop('db_name', None)
        session.pop('db_connected', None)
        
        return jsonify({
            'success': True,
            'message': 'Disconnected from database'
        })
        
    except Exception as e:
        logger.error(f"Failed to disconnect: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to disconnect from database'
        }), 500
