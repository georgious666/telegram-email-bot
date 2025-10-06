#!/bin/bash

# Quick start script for Telegram Email Bot

echo "🤖 Starting Telegram Email Collection Bot..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found!"
    echo "   Please copy env.example to .env and configure it."
    exit 1
fi

# Run the bot
echo "✅ Virtual environment activated"
echo "✅ Starting bot..."
echo ""
python main.py
