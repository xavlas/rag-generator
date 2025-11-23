#!/bin/bash

# Setup script for downloading the sentence-transformers model
# This helps resolve network/DNS issues by pre-downloading the model

set -e

echo "=========================================="
echo "RAG Knowledge Base - Model Setup"
echo "=========================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Navigate to backend directory
cd "$(dirname "$0")/backend"

echo -e "\n${YELLOW}Step 1: Checking Python installation${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found: $(python3 --version)${NC}"

echo -e "\n${YELLOW}Step 2: Checking/Creating virtual environment${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

echo -e "\n${YELLOW}Step 3: Activating virtual environment${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

echo -e "\n${YELLOW}Step 4: Installing dependencies${NC}"
echo "This may take a few minutes..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}✓ Dependencies installed${NC}"

echo -e "\n${YELLOW}Step 5: Checking network connectivity${NC}"
if ping -c 1 huggingface.co &> /dev/null; then
    echo -e "${GREEN}✓ Can reach huggingface.co${NC}"
else
    echo -e "${YELLOW}⚠ Cannot ping huggingface.co${NC}"
    echo "This might cause issues, but let's try anyway..."
fi

echo -e "\n${YELLOW}Step 6: Downloading embedding model${NC}"
echo "This is the critical step that may have failed before..."

# Set environment variables to help with caching
export SENTENCE_TRANSFORMERS_HOME="$(pwd)/model_cache"
export HF_HOME="$HOME/.cache/huggingface"

# Run the download script
if python download_model.py; then
    echo -e "\n${GREEN}=========================================="
    echo "✓ SUCCESS! Model downloaded successfully"
    echo "==========================================${NC}"
    echo ""
    echo "The model is now cached locally and won't need"
    echo "to be downloaded again."
    echo ""
    echo "You can now start the application with:"
    echo "  cd .."
    echo "  ./start.sh"
    echo ""
else
    echo -e "\n${RED}=========================================="
    echo "❌ Model download failed"
    echo "==========================================${NC}"
    echo ""
    echo "Please check the error messages above and refer to:"
    echo "  FIX_NETWORK_ERROR.md"
    echo ""
    echo "Common solutions:"
    echo "  1. Check internet connection"
    echo "  2. Flush DNS cache:"
    echo "     sudo dscacheutil -flushcache"
    echo "     sudo killall -HUP mDNSResponder"
    echo "  3. Try different DNS servers:"
    echo "     sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 8.8.4.4"
    echo "  4. Try a different network or VPN"
    echo ""
    exit 1
fi

deactivate
