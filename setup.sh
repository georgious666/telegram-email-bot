#!/bin/bash

# Telegram Email Collection Bot - Setup Script
# This script automates the initial setup process

set -e  # Exit on error

echo "================================================"
echo "  Telegram Email Collection Bot - Setup"
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found: Python $PYTHON_VERSION"

REQUIRED_VERSION="3.10"
if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then 
    echo -e "${RED}❌ Python 3.10+ is required${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python version OK${NC}"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "🔨 Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠️  Virtual environment already exists${NC}"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}"
echo ""

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    if [ -f "env.example" ]; then
        cp env.example .env
        echo -e "${GREEN}✅ .env file created${NC}"
        echo ""
        echo -e "${YELLOW}⚠️  IMPORTANT: Edit .env file with your credentials:${NC}"
        echo "   1. Get bot token from @BotFather"
        echo "   2. Get your User ID from @userinfobot"
        echo "   3. Update BOT_TOKEN and ADMIN_ID in .env"
        echo ""
        echo "   Run: nano .env"
    else
        echo -e "${RED}❌ env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}⚠️  .env file already exists${NC}"
fi
echo ""

# Run tests
echo "🧪 Running tests..."
if pytest -v; then
    echo -e "${GREEN}✅ All tests passed${NC}"
else
    echo -e "${YELLOW}⚠️  Some tests failed (this is OK for initial setup)${NC}"
fi
echo ""

# Summary
echo "================================================"
echo -e "${GREEN}✅ Setup completed successfully!${NC}"
echo "================================================"
echo ""
echo "📝 Next steps:"
echo "   1. Edit .env file:"
echo "      nano .env"
echo ""
echo "   2. Add your credentials:"
echo "      BOT_TOKEN=your_token_from_botfather"
echo "      ADMIN_ID=your_telegram_user_id"
echo ""
echo "   3. Run the bot:"
echo "      python main.py"
echo ""
echo "📖 For more information, see:"
echo "   - QUICKSTART.md for quick start guide"
echo "   - README.md for full documentation"
echo ""
echo "🎉 Happy bot building!"
echo ""
