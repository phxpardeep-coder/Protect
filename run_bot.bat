
@echo off
echo ========================================
echo    Channel Protection Bot Startup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please create .env file with your BOT_TOKEN
    echo You can copy .env.example to .env and add your token
    pause
    exit /b 1
)

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt --quiet

REM Start the bot
echo.
echo Starting bot...
echo Press Ctrl+C to stop
echo ========================================
echo.
python bot.py

pause
