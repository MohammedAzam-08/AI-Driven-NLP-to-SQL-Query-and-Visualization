"""
Test configuration for pytest
"""
import pytest
import sys
import os

# Add backend directory to Python path
backend_dir = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, backend_dir)

@pytest.fixture
def client():
    """Test client fixture"""
    from main import create_app
    app = create_app('testing')
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client

@pytest.fixture
def app_context():
    """Application context fixture"""
    from main import create_app
    app = create_app('testing')
    
    with app.app_context():
        yield app
