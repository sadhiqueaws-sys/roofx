@echo off
echo 🏗️ RoofX Construction - Backend Setup
echo ========================================
echo.

echo 📦 Installing Python dependencies...
pip install flask flask-cors psycopg2-binary python-dotenv bcrypt

echo.
echo 🔧 Setting up database...
echo Creating database and tables...

REM Try to create database using psql
psql -U postgres -c "CREATE DATABASE roofx_db;" 2>nul
if %errorlevel% neq 0 (
    echo ⚠️  Database may already exist or PostgreSQL not running
    echo Please ensure PostgreSQL is installed and running
    echo.
    echo If you don't have PostgreSQL installed:
    echo 1. Run: setup_postgresql.ps1
    echo 2. Or download from: https://www.postgresql.org/download/windows/
    echo.
)

echo 🗄️ Running database setup script...
psql -U postgres -d roofx_db -f database_setup.sql 2>nul
if %errorlevel% neq 0 (
    echo ⚠️  Database setup may have failed
    echo Please run manually: psql -U postgres -d roofx_db -f database_setup.sql
)

echo.
echo 🚀 Starting backend server...
echo Backend will be available at: http://localhost:5000
echo API Health Check: http://localhost:5000/api/health
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
