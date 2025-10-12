"""
Backend API Routes - Query Operations (NLP to SQL)
"""
from flask import Blueprint, request, jsonify, session
from ..core.gemini_client import GeminiClient
from ..core.database_manager import DatabaseManager
import logging

logger = logging.getLogger(__name__)

# Create blueprint
query_bp = Blueprint('query', __name__, url_prefix='/api/query')

# Initialize clients
gemini_client = GeminiClient()
db_manager = DatabaseManager()

@query_bp.route('/nlp-to-sql', methods=['POST'])
def convert_nlp_to_sql():
    """Convert natural language query to SQL"""
    try:
        data = request.get_json()
        
        if 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing query parameter'
            }), 400
        
        # Check if Gemini API is configured
        if not gemini_client.is_configured():
            return jsonify({
                'success': False,
                'error': 'Gemini API not configured. Please set your API key.'
            }), 400
        
        # Check if connected to database
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        natural_language = data['query']
        
        # Get database schema
        try:
            schema_info = db_manager.get_schema_info()
        except Exception as e:
            logger.error(f"Failed to get schema: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 500
        
        # Convert to SQL using Gemini AI
        success, result = gemini_client.generate_sql_query(natural_language, schema_info)
        
        if success:
            return jsonify({
                'success': True,
                'sql_query': result['sql_query'],
                'explanation': result['explanation'],
                'confidence': result['confidence']
            })
        else:
            return jsonify({
                'success': False,
                'error': result
            }), 400
            
    except Exception as e:
        logger.error(f"NLP to SQL conversion failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to convert natural language to SQL'
        }), 500

@query_bp.route('/execute-nlp', methods=['POST'])
def execute_nlp_query():
    """Convert natural language to SQL and execute it"""
    try:
        data = request.get_json()
        
        if 'query' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing query parameter'
            }), 400
        
        # Check if Gemini API is configured
        if not gemini_client.is_configured():
            return jsonify({
                'success': False,
                'error': 'Gemini API not configured. Please set your API key.'
            }), 400
        
        # Check if connected to database
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        natural_language = data['query']
        
        # Get database schema
        try:
            schema_info = db_manager.get_schema_info()
        except Exception as e:
            logger.error(f"Failed to get schema: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 500
        
        # Convert to SQL using Gemini AI
        sql_success, sql_result = gemini_client.generate_sql_query(natural_language, schema_info)
        
        if not sql_success:
            return jsonify({
                'success': False,
                'error': f'Failed to generate SQL: {sql_result}'
            }), 400
        
        sql_query = sql_result['sql_query']
        
        # Execute the generated SQL query
        exec_success, exec_result = db_manager.execute_query(sql_query)
        
        if exec_success:
            return jsonify({
                'success': True,
                'sql_query': sql_query,
                'explanation': sql_result['explanation'],
                'confidence': sql_result['confidence'],
                'result': exec_result
            })
        else:
            return jsonify({
                'success': False,
                'error': f'SQL execution failed: {exec_result}',
                'sql_query': sql_query,
                'explanation': sql_result['explanation']
            }), 400
            
    except Exception as e:
        logger.error(f"NLP query execution failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to execute natural language query'
        }), 500

@query_bp.route('/validate-sql', methods=['POST'])
def validate_sql():
    """Validate SQL query syntax"""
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
        
        # Try to prepare the query without executing it
        try:
            # Add LIMIT 0 to prevent actual data retrieval for validation
            validation_query = f"EXPLAIN {sql_query}"
            success, result = db_manager.execute_query(validation_query)
            
            if success:
                return jsonify({
                    'success': True,
                    'message': 'SQL query is valid',
                    'query': sql_query
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'Invalid SQL: {result}'
                }), 400
                
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'SQL validation failed: {str(e)}'
            }), 400
            
    except Exception as e:
        logger.error(f"SQL validation failed: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to validate SQL query'
        }), 500

@query_bp.route('/suggestions', methods=['POST'])
def get_query_suggestions():
    """Get query suggestions based on database schema"""
    try:
        # Check if connected to database
        if not session.get('db_connected'):
            return jsonify({
                'success': False,
                'error': 'No database connection. Please connect to a database first.'
            }), 400
        
        # Get database schema
        try:
            schema_info = db_manager.get_schema_info()
        except Exception as e:
            logger.error(f"Failed to get schema: {str(e)}")
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve database schema'
            }), 500
        
        # Generate suggestions based on schema
        suggestions = []
        
        for table_name, table_info in schema_info.get('tables', {}).items():
            # Basic queries for each table
            suggestions.extend([
                f"Show all records from {table_name}",
                f"Count records in {table_name}",
                f"Show unique values in {table_name}"
            ])
            
            # Suggestions based on columns
            columns = [col['name'] for col in table_info.get('columns', [])]
            if columns:
                suggestions.append(f"Show {', '.join(columns[:3])} from {table_name}")
        
        # Add some common query patterns
        suggestions.extend([
            "Show the total number of records in each table",
            "Find the most recent records",
            "Show records grouped by category",
            "Find records with null values"
        ])
        
        return jsonify({
            'success': True,
            'suggestions': suggestions[:10]  # Limit to 10 suggestions
        })
        
    except Exception as e:
        logger.error(f"Failed to get suggestions: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to get query suggestions'
        }), 500
