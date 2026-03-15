@echo off
echo Starting local server for RoofX Construction website...
echo.
echo Your website will be available at: http://localhost:8080
echo Press Ctrl+C to stop the server
echo.

REM Try to use Python if available
python -m http.server 8080 2>nul
if %errorlevel% neq 0 (
    echo Python not found. Trying Python3...
    python3 -m http.server 8080 2>nul
    if %errorlevel% neq 0 (
        echo Python3 not found either.
        echo.
        echo Alternative: Just double-click index.html to open in your browser directly.
        echo.
        pause
    )
)
