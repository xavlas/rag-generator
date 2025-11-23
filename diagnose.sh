#!/bin/bash
# Diagnostic Script for RAG System with Ollama

echo "🔍 RAG System Diagnostic"
echo "========================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check Ollama
echo -e "${BLUE}🔎 Checking Ollama...${NC}"
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Ollama is running${NC}"
    OLLAMA_STATUS=true
    
    # List models
    MODELS=$(curl -s http://localhost:11434/api/tags | python3 -c "import json,sys; data=json.load(sys.stdin); print(', '.join([m['name'].split(':')[0] for m in data.get('models', [])]) if data.get('models') else 'No models')" 2>/dev/null)
    echo "   Available models: $MODELS"
else
    echo -e "${RED}❌ Ollama is NOT running${NC}"
    echo "   Start with: ollama serve (in a new terminal)"
    OLLAMA_STATUS=false
fi
echo ""

# Check Backend
echo -e "${BLUE}🔎 Checking Backend...${NC}"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is running${NC}"
    BACKEND_STATUS=true
    
    # Check LLM provider
    STATS=$(curl -s http://localhost:8000/api/stats)
    LLM_PROVIDER=$(echo "$STATS" | python3 -c "import json,sys; print(json.load(sys.stdin).get('llm_provider', 'Unknown'))" 2>/dev/null)
    echo "   LLM Provider: $LLM_PROVIDER"
else
    echo -e "${RED}❌ Backend is NOT running${NC}"
    echo "   Start with: cd backend && source venv/bin/activate && python -m uvicorn app.main:app --port 8000"
    BACKEND_STATUS=false
fi
echo ""

# Check Frontend
echo -e "${BLUE}🔎 Checking Frontend...${NC}"
if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is running${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend is NOT running${NC}"
    echo "   Start with: cd frontend && npm run dev"
fi
echo ""

# Check .env file
echo -e "${BLUE}🔎 Checking Configuration...${NC}"
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✅ .env file found${NC}"
    
    OLLAMA_URL=$(grep "OLLAMA_BASE_URL" backend/.env | cut -d'=' -f2)
    OLLAMA_MODEL=$(grep "OLLAMA_MODEL" backend/.env | cut -d'=' -f2)
    OPENAI_KEY=$(grep "OPENAI_API_KEY" backend/.env | cut -d'=' -f2)
    
    echo "   OLLAMA_BASE_URL: $OLLAMA_URL"
    echo "   OLLAMA_MODEL: $OLLAMA_MODEL"
    
    if [ -z "$OPENAI_KEY" ] || [ "$OPENAI_KEY" = "" ]; then
        echo -e "${GREEN}   OPENAI_API_KEY: (empty - using Ollama)${NC}"
    else
        echo "   OPENAI_API_KEY: (configured)"
    fi
else
    echo -e "${YELLOW}⚠️  .env file NOT found${NC}"
    echo "   Copy backend/.env.example to backend/.env"
fi
echo ""

# Check Python dependencies
echo -e "${BLUE}🔎 Checking Python dependencies...${NC}"
if [ -d "backend/venv" ]; then
    echo -e "${GREEN}✅ Virtual environment exists${NC}"
    
    source backend/venv/bin/activate 2>/dev/null
    
    # Check key packages
    PACKAGES=("fastapi" "uvicorn" "sentence-transformers" "torch" "numpy")
    for pkg in "${PACKAGES[@]}"; do
        if python -c "import $pkg" 2>/dev/null; then
            echo -e "${GREEN}   ✓ $pkg${NC}"
        else
            echo -e "${RED}   ✗ $pkg (missing)${NC}"
        fi
    done
else
    echo -e "${RED}❌ Virtual environment NOT found${NC}"
    echo "   Create with: cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
fi
echo ""

# Ports check
echo -e "${BLUE}🔎 Checking Ports...${NC}"
PORTS=(8000 5173 11434)
for port in "${PORTS[@]}"; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo -e "${GREEN}✅ Port $port is in use${NC}"
    else
        echo -e "${RED}❌ Port $port is NOT in use${NC}"
    fi
done
echo ""

# Summary
echo -e "${BLUE}📊 Summary${NC}"
echo "==========="
if [ "$OLLAMA_STATUS" = true ] && [ "$BACKEND_STATUS" = true ]; then
    echo -e "${GREEN}✅ Everything looks good!${NC}"
    echo ""
    echo "Your RAG system is ready:"
    echo "- Frontend:   http://localhost:5173"
    echo "- Backend:    http://localhost:8000"
    echo "- API Docs:   http://localhost:8000/docs"
    echo "- Ollama API: http://localhost:11434"
else
    echo -e "${YELLOW}⚠️  Some components are not running${NC}"
    echo ""
    if [ "$OLLAMA_STATUS" = false ]; then
        echo "1. Start Ollama:"
        echo "   ollama serve"
    fi
    if [ "$BACKEND_STATUS" = false ]; then
        echo "2. Start Backend:"
        echo "   cd backend && source venv/bin/activate && python -m uvicorn app.main:app --port 8000"
    fi
fi
echo ""
