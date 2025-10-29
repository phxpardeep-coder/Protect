
#!/bin/bash

# Channel Protection Bot Startup Script

echo "\ud83d\udee1\ufe0f  Starting Channel Protection Bot..."
echo "=================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "\u274c Python3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "\u274c .env file not found!"
    echo "Please create .env file with your BOT_TOKEN"
    echo "You can copy .env.example to .env and add your token"
    exit 1
fi

# Check if requirements are installed
echo "\ud83d\udce6 Checking dependencies..."
pip3 install -r requirements.txt --quiet

# Start the bot
echo "\ud83d\ude80 Starting bot..."
echo "Press Ctrl+C to stop"
echo "=================================="
python3 bot.py
