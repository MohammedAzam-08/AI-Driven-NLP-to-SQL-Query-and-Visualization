import urllib.parse
from sqlalchemy import create_engine, text
import getpass

def test_sqlalchemy_connection():
    """Test SQLAlchemy connection with proper URL encoding"""
    
    print("Enter your MySQL root password:")
    password = getpass.getpass("Password: ")
    
    # URL encode the password to handle special characters
    encoded_password = urllib.parse.quote_plus(password)
    
    print(f"Original password length: {len(password)}")
    print(f"Encoded password length: {len(encoded_password)}")
    
    connection_string = f"mysql+pymysql://root:{encoded_password}@localhost:3306"
    print(f"Connection string: mysql+pymysql://root:***@localhost:3306")
    
    try:
        engine = create_engine(connection_string)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            print("✅ SQLAlchemy connection successful!")
            
            # Get databases
            result = conn.execute(text("SHOW DATABASES"))
            databases = [row[0] for row in result]
            print(f"Found {len(databases)} user databases:")
            for db in databases:
                if db not in ['information_schema', 'performance_schema', 'mysql', 'sys']:
                    print(f"  - {db}")
        
        return True
        
    except Exception as e:
        print(f"❌ SQLAlchemy connection failed: {e}")
        return False

if __name__ == "__main__":
    test_sqlalchemy_connection()
