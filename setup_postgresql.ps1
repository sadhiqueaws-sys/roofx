# PostgreSQL Setup Script for RoofX Construction
# This script will help install PostgreSQL on Windows

Write-Host "🏗️ RoofX Construction - PostgreSQL Setup" -ForegroundColor Blue
Write-Host "=========================================" -ForegroundColor Blue

# Check if PostgreSQL is already installed
try {
    $pgVersion = psql --version 2>$null
    Write-Host "✅ PostgreSQL is already installed: $pgVersion" -ForegroundColor Green
    Write-Host "You can proceed with database setup using the existing installation." -ForegroundColor Yellow
    exit 0
} catch {
    Write-Host "❌ PostgreSQL not found. Installing..." -ForegroundColor Red
}

# Download PostgreSQL installer
Write-Host "📥 Downloading PostgreSQL installer..." -ForegroundColor Yellow
$installerUrl = "https://get.enterprisedb.com/postgresql/postgresql-16.1-1-windows-x64.exe"
$installerPath = "$env:TEMP\postgresql-installer.exe"

try {
    Invoke-WebRequest -Uri $installerUrl -OutFile $installerPath -ErrorAction Stop
    Write-Host "✅ Download completed" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to download PostgreSQL installer" -ForegroundColor Red
    Write-Host "Please download manually from: https://www.postgresql.org/download/windows/" -ForegroundColor Yellow
    exit 1
}

# Run installer
Write-Host "🚀 Starting PostgreSQL installation..." -ForegroundColor Yellow
Write-Host "Please follow these steps during installation:" -ForegroundColor Cyan
Write-Host "1. Select 'PostgreSQL Server' component" -ForegroundColor White
Write-Host "2. Set password: postgres123 (remember this!)" -ForegroundColor White
Write-Host "3. Set port: 5432 (default)" -ForegroundColor White
Write-Host "4. Keep all other settings default" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "Press any key to start installation..." -ForegroundColor Cyan
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Start-Process -FilePath $installerPath -Wait

# Clean up
Remove-Item $installerPath -Force -ErrorAction SilentlyContinue

# Verify installation
try {
    $pgVersion = psql --version 2>$null
    Write-Host "✅ PostgreSQL installed successfully: $pgVersion" -ForegroundColor Green
    Write-Host "" -ForegroundColor White
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "1. Update your .env file with DB_PASSWORD=postgres123" -ForegroundColor White
    Write-Host "2. Run: python app.py to start the backend" -ForegroundColor White
    Write-Host "3. Visit: http://localhost:5000/api/health to test" -ForegroundColor White
} catch {
    Write-Host "❌ Installation may have failed. Please check manually." -ForegroundColor Red
    Write-Host "Try restarting your computer and running this script again." -ForegroundColor Yellow
}
