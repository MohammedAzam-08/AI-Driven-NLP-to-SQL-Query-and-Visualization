import pymysql
from sqlalchemy import create_engine, text
import getpass

def test_mysql_connection():
    """Test MySQL connection with different approaches"""
    
    # Get password from user
    print("Enter your MySQL root password:")
    password = getpass.getpass("Password: ")
    
    # Test 1: Direct PyMySQL connection
    print("=== Test 1: Direct PyMySQL Connection ===")
    try:
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password=password,
            charset='utf8mb4'
        )
        print("✅ Direct PyMySQL connection successful!")
        
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print(f"Found {len(databases)} databases:")
            for db in databases:
                print(f"  - {db[0]}")
        
        connection.close()
        
    except Exception as e:
        print(f"❌ Direct PyMySQL connection failed: {e}")
        return False
    
    # Test 2: SQLAlchemy connection
    print("\n=== Test 2: SQLAlchemy Connection ===")
    try:
        connection_string = f"mysql+pymysql://root:{password}@localhost:3306"
        print(f"Connection string: mysql+pymysql://root:***@localhost:3306")
        
        engine = create_engine(connection_string)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            print("✅ SQLAlchemy connection successful!")
            
            # Get databases
            result = conn.execute(text("SHOW DATABASES"))
            databases = [row[0] for row in result]
            print(f"Found {len(databases)} databases:")
            for db in databases:
                if db not in ['information_schema', 'performance_schema', 'mysql', 'sys']:
                    print(f"  - {db}")
        
        return True
        
    except Exception as e:
        print(f"❌ SQLAlchemy connection failed: {e}")
        return False

if __name__ == "__main__":
    test_mysql_connection()
