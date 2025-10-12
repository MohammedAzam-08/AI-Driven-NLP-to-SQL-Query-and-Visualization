#!/usr/bin/env python3
"""
Test MySQL connection directly
"""
import pymysql
from sqlalchemy import create_engine, text

def test_direct_connection():
    """Test direct PyMySQL connection"""
    try:
        print("Testing direct PyMySQL connection...")
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password='Anavatti@123',  # Try empty password first
            charset='utf8mb4'
        )
        print("✅ Direct PyMySQL connection successful!")
        
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES")
            databases = [row[0] for row in cursor.fetchall()]
            print(f"Available databases: {databases}")
        
        connection.close()
        return True
    except Exception as e:
        print(f"❌ Direct PyMySQL connection failed: {e}")
        return False

def test_sqlalchemy_connection():
    """Test SQLAlchemy connection"""
    try:
        print("\nTesting SQLAlchemy connection...")
        # Empty password - no colon after username
        connection_string = "mysql+pymysql://root@localhost:3306"
        print(f"Connection string: {connection_string}")
        
        engine = create_engine(connection_string)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT VERSION()"))
            version = result.fetchone()[0]
            print(f"✅ SQLAlchemy connection successful! MySQL version: {version}")
            
            # Get databases
            result = conn.execute(text("SHOW DATABASES"))
            databases = [row[0] for row in result if row[0] not in ['information_schema', 'performance_schema', 'mysql', 'sys']]
            print(f"User databases: {databases}")
        
        return True
    except Exception as e:
        print(f"❌ SQLAlchemy connection failed: {e}")
        return False

def test_sqlalchemy_with_dict():
    """Test SQLAlchemy connection using dictionary parameters"""
    try:
        print("\nTesting SQLAlchemy with dict parameters...")
        
        engine = create_engine(
            "mysql+pymysql://",
            connect_args={
                'host': 'localhost',
                'port': 3306,
                'user': 'root',
                'password': '',  # Empty password
                'charset': 'utf8mb4'
            }
        )
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT VERSION()"))
            version = result.fetchone()[0]
            print(f"✅ SQLAlchemy dict connection successful! MySQL version: {version}")
            
            # Get databases
            result = conn.execute(text("SHOW DATABASES"))
            databases = [row[0] for row in result if row[0] not in ['information_schema', 'performance_schema', 'mysql', 'sys']]
            print(f"User databases: {databases}")
        
        return True
    except Exception as e:
        print(f"❌ SQLAlchemy dict connection failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing MySQL connections...")
    print("=" * 50)
    
    # Test all connection methods
    direct_ok = test_direct_connection()
    sqlalchemy_ok = test_sqlalchemy_connection()
    sqlalchemy_dict_ok = test_sqlalchemy_with_dict()
    sqlalchemy_dict_ok = test_sqlalchemy_with_dict()
    
    print("\n" + "=" * 50)
    if direct_ok and (sqlalchemy_ok or sqlalchemy_dict_ok):
        print("✅ At least one connection method works!")
        if direct_ok and sqlalchemy_dict_ok:
            print("✅ Both direct and SQLAlchemy dict connections work!")
    else:
        print("❌ All connection tests failed. Check your MySQL credentials.")
    
    print("\nNOTE: Make sure to replace '123' with your actual MySQL password in this script!")
