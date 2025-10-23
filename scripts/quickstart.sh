#!/bin/bash
# =============================================================================
# Quick Start Script - Get Up and Running Fast
# =============================================================================
#
# This script helps you get started with Merge Amazon Associates Integration
# in just a few commands.
#
# Usage: ./scripts/quickstart.sh
#
# =============================================================================

set -e

echo "========================================="
echo "Merge Amazon Associates - Quick Start"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}This script will help you set up the application.${NC}"
echo ""

# Step 1: Check if .env exists
echo "Step 1: Environment Configuration"
echo "----------------------------------"
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env file${NC}"
    echo ""
    echo -e "${YELLOW}⚠️  IMPORTANT: You need to edit .env with your settings!${NC}"
    echo ""
    echo "Required changes:"
    echo "1. Update DATABASE_URL with your PostgreSQL credentials"
    echo "2. Generate SECRET_KEY: openssl rand -hex 32"
    echo "3. Generate ENCRYPTION_KEY: python scripts/generate_keys.py"
    echo ""
    read -p "Press Enter to edit .env now (or Ctrl+C to skip)..." 
    ${EDITOR:-nano} .env
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

echo ""

# Step 2: Virtual Environment
echo "Step 2: Python Virtual Environment"
echo "-----------------------------------"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

echo ""

# Step 3: Install Dependencies
echo "Step 3: Installing Dependencies"
echo "--------------------------------"
echo "This may take a few minutes..."
pip install --upgrade pip >/dev/null 2>&1
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

echo ""

# Step 4: Check Services
echo "Step 4: Checking Services"
echo "-------------------------"

# Check PostgreSQL
if psql --version >/dev/null 2>&1; then
    echo -e "${GREEN}✓ PostgreSQL client available${NC}"
else
    echo -e "${YELLOW}⚠ PostgreSQL client not found${NC}"
    echo "  Install: sudo apt install postgresql (Ubuntu)"
    echo "  Install: brew install postgresql (macOS)"
fi

# Check Redis
if redis-cli --version >/dev/null 2>&1; then
    echo -e "${GREEN}✓ Redis client available${NC}"
else
    echo -e "${YELLOW}⚠ Redis client not found${NC}"
    echo "  Install: sudo apt install redis (Ubuntu)"
    echo "  Install: brew install redis (macOS)"
fi

echo ""

# Step 5: Database Setup
echo "Step 5: Database Setup"
echo "----------------------"

# Try to run migrations
if alembic upgrade head 2>/dev/null; then
    echo -e "${GREEN}✓ Database migrations applied${NC}"
else
    echo -e "${YELLOW}⚠ Could not run migrations${NC}"
    echo "  Make sure PostgreSQL is running and DATABASE_URL is correct"
    echo "  Manual command: alembic upgrade head"
fi

echo ""

# Step 6: Generate Keys
echo "Step 6: Security Keys"
echo "---------------------"
echo "Generating secure keys for your .env file..."
echo ""
python scripts/generate_keys.py

echo ""

# Final Instructions
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo -e "${GREEN}✓ Application is ready to run${NC}"
echo ""
echo "To start the application:"
echo ""
echo -e "${BLUE}# Terminal 1 - API Server${NC}"
echo "uvicorn app.main:app --reload --port 8000"
echo ""
echo -e "${BLUE}# Terminal 2 - Celery Worker${NC}"
echo "celery -A app.tasks.celery_app worker --loglevel=info"
echo ""
echo -e "${BLUE}# Terminal 3 - Celery Beat (Scheduler)${NC}"
echo "celery -A app.tasks.celery_app beat --loglevel=info"
echo ""
echo -e "${BLUE}# Terminal 4 - Flower (Monitoring - Optional)${NC}"
echo "celery -A app.tasks.celery_app flower --port=5555"
echo ""
echo "Or use Docker:"
echo ""
echo -e "${BLUE}docker-compose up -d${NC}"
echo ""
echo "Then visit:"
echo "• API Docs: http://localhost:8000/docs"
echo "• API Health: http://localhost:8000/health"
echo "• Flower UI: http://localhost:5555"
echo ""
echo "========================================="
echo ""

