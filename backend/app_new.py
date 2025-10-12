"""
Main Flask Application
Restructured backend application with proper organization
"""
from flask import Flask, render_template, session, redirect, url_for
from flask_cors import CORS
import logging
import os
from dotenv import load_dotenv

# Import configuration
from .config import config

# Import API blueprints
from .api.database import database_bp
from .api.query import query_bp

# Load environment variables
load_dotenv()

def create_app(config_name=None):
    """Application factory pattern"""
    
    # Create Flask application
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.environ.get('FLASK_ENV', 'development')
    app.config.from_object(config[config_name])
    
    # Initialize CORS
    CORS(app, origins=app.config['CORS_ORIGINS'])
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Register blueprints
    app.register_blueprint(database_bp)
    app.register_blueprint(query_bp)
    
    # Main routes
    @app.route('/')
    def index():
        """Home page"""
        return render_template('index.html')
    
    @app.route('/admin')
    def admin():
        """Admin dashboard"""
        return render_template('admin/dashboard.html')
    
    @app.route('/chatbot')
    def chatbot():
        """Chatbot interface"""
        return render_template('chatbot.html')
    
    @app.route('/connect-db')
    def connect_db():
        """Database connection page"""
        return render_template('connect_db.html')
    
    @app.route('/select-db')
    def select_db():
        """Database selection page"""
        if not session.get('db_host'):
            return redirect(url_for('connect_db'))
        return render_template('select_db.html')
    
    @app.route('/set-api-key')
    def set_api_key():
        """API key configuration page"""
        return render_template('set_api_key.html')
    
    # API Routes for configuration
    @app.route('/api/config/gemini-key', methods=['POST'])
    def set_gemini_key():
        """Set Gemini API key"""
        from flask import request, jsonify
        from .core.gemini_client import GeminiClient
        
        try:
            data = request.get_json()
            api_key = data.get('api_key')
            
            if not api_key:
                return jsonify({
                    'success': False,
                    'error': 'API key is required'
                }), 400
            
            # Test the API key
            gemini_client = GeminiClient(api_key)
            success, message = gemini_client.test_api_connection()
            
            if success:
                # Store in session (in production, use secure storage)
                session['gemini_api_key'] = api_key
                return jsonify({
                    'success': True,
                    'message': 'API key configured successfully'
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'Invalid API key: {message}'
                }), 400
                
        except Exception as e:
            return jsonify({
                'success': False,
                'error': 'Failed to configure API key'
            }), 500
    
    @app.route('/api/config/status', methods=['GET'])
    def get_config_status():
        """Get configuration status"""
        from flask import jsonify
        
        return jsonify({
            'success': True,
            'status': {
                'gemini_configured': 'gemini_api_key' in session,
                'database_connected': session.get('db_connected', False),
                'current_database': session.get('db_name')
            }
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500
    
    return app

# Create application instance
app = create_app()

if __name__ == '__main__':
    # Development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
