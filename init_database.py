#!/usr/bin/env python3
"""
Database Initialization Script for RoofX Construction
This script will create the database and tables automatically
"""

import psycopg2
import os
from dotenv import load_dotenv
import sys

load_dotenv()

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect to PostgreSQL default database
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres123'),
            database='postgres'  # Default database
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE {os.getenv('DB_NAME', 'roofx_db')}")
        print(f"✅ Database '{os.getenv('DB_NAME', 'roofx_db')}' created successfully")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.errors.DuplicateDatabase:
        print(f"✅ Database '{os.getenv('DB_NAME', 'roofx_db')}' already exists")
        return True
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def setup_tables():
    """Create tables and insert initial data"""
    try:
        # Connect to the created database
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres123'),
            database=os.getenv('DB_NAME', 'roofx_db')
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Read and execute the SQL setup script
        with open('database_setup.sql', 'r') as file:
            sql_script = file.read()
        
        cursor.execute(sql_script)
        print("✅ Tables created and initial data inserted successfully")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error setting up tables: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=os.getenv('DB_PORT', '5432'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres123'),
            database=os.getenv('DB_NAME', 'roofx_db')
        )
        cursor = conn.cursor()
        
        # Test query
        cursor.execute("SELECT COUNT(*) FROM contacts")
        count = cursor.fetchone()[0]
        print(f"✅ Database connection successful - {count} contacts in database")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def main():
    print("🏗️ RoofX Construction - Database Setup")
    print("=====================================")
    print()
    
    # Check if PostgreSQL is available
    try:
        import psycopg2
        print("✅ psycopg2 driver is installed")
    except ImportError:
        print("❌ psycopg2 driver not found. Installing...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "psycopg2-binary"])
        print("✅ psycopg2 driver installed")
    
    print()
    print("🔧 Setting up database...")
    
    # Step 1: Create database
    if not create_database():
        print("❌ Failed to create database")
        return False
    
    # Step 2: Setup tables
    if not setup_tables():
        print("❌ Failed to setup tables")
        return False
    
    # Step 3: Test connection
    if not test_connection():
        print("❌ Failed to connect to database")
        return False
    
    print()
    print("🎉 Database setup completed successfully!")
    print("You can now start the backend server with: python app.py")
    print()
    print("📝 Configuration:")
    print(f"  Host: {os.getenv('DB_HOST', 'localhost')}")
    print(f"  Port: {os.getenv('DB_PORT', '5432')}")
    print(f"  Database: {os.getenv('DB_NAME', 'roofx_db')}")
    print(f"  User: {os.getenv('DB_USER', 'postgres')}")
    print()
    print("🚀 Next steps:")
    print("  1. Start backend: python app.py")
    print("  2. Test API: http://localhost:5000/api/health")
    print("  3. Access admin: http://localhost:8080/admin.html")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
