#!/bin/bash

# RAG Knowledge Base - Auto Setup Script
# Setup automatique pour macOS/Linux

set -e  # Exit on error

echo "🚀 RAG Knowledge Base - Auto Setup"
echo "===================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check Python
echo "📋 Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python $PYTHON_VERSION${NC}"

# Check Node.js
echo "📋 Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found${NC}"
    echo "   Install from: https://nodejs.org/"
    exit 1
fi
NODE_VERSION=$(node --version)
echo -e "${GREEN}✅ Node.js $NODE_VERSION${NC}"

# Backend Setup
echo ""
echo -e "${YELLOW}📦 Setting up Backend...${NC}"
cd backend

# Create venv
if [ ! -d "venv" ]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "   Installing dependencies..."
pip install -q -r requirements.txt

# Copy .env if not exists
if [ ! -f ".env" ]; then
    echo "   Creating .env file..."
    cp .env.example .env
    echo "   ⚠️  Edit backend/.env with your OpenAI key (optional)"
fi

cd ..
echo -e "${GREEN}✅ Backend setup complete${NC}"

# Frontend Setup
echo ""
echo -e "${YELLOW}📦 Setting up Frontend...${NC}"
cd frontend

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo "   Installing dependencies..."
    npm install --quiet
else
    echo "   Dependencies already installed"
fi

cd ..
echo -e "${GREEN}✅ Frontend setup complete${NC}"

# Final checks
echo ""
echo -e "${YELLOW}🔍 Running health checks...${NC}"
python3 health_check.py

echo ""
echo -e "${GREEN}🎉 Setup complete!${NC}"
echo ""
echo "📍 To start the application:"
echo "   ./start.sh"
echo ""
echo "Or manually:"
echo "   Terminal 1: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "   Terminal 2: cd frontend && npm run dev"
echo ""
