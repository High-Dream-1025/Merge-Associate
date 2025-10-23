#!/bin/bash
# =============================================================================
# Test Setup Script - Verify Installation
# =============================================================================
#
# This script tests that all components are properly installed and running.
#
# Usage: ./scripts/test_setup.sh
#
# =============================================================================

set -e  # Exit on error

echo "========================================="
echo "Merge Amazon Associates - Setup Test"
echo "========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Function to print test result
test_result() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $2"
        ((PASSED++))
    else
        echo -e "${RED}✗ FAIL${NC}: $2"
        ((FAILED++))
    fi
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

echo "1. Checking System Dependencies"
echo "--------------------------------"

# Check Python version
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    if [[ "$PYTHON_VERSION" > "3.11" ]] || [[ "$PYTHON_VERSION" == "3.11"* ]]; then
        test_result 0 "Python 3.11+ installed ($PYTHON_VERSION)"
    else
        test_result 1 "Python 3.11+ required (found $PYTHON_VERSION)"
    fi
else
    test_result 1 "Python 3 not found"
fi

# Check PostgreSQL
if command_exists psql; then
    test_result 0 "PostgreSQL client installed"
else
    test_result 1 "PostgreSQL client not found"
fi

# Check Redis
if command_exists redis-cli; then
    test_result 0 "Redis client installed"
else
    test_result 1 "Redis client not found"
fi

# Check Docker (optional)
if command_exists docker; then
    test_result 0 "Docker installed (optional)"
else
    echo -e "${YELLOW}⚠ SKIP${NC}: Docker not found (optional)"
fi

echo ""
echo "2. Checking Python Virtual Environment"
echo "---------------------------------------"

# Check if virtual environment exists
if [ -d "venv" ]; then
    test_result 0 "Virtual environment directory exists"
else
    test_result 1 "Virtual environment not found (run: python3 -m venv venv)"
fi

echo ""
echo "3. Checking Environment Configuration"
echo "--------------------------------------"

# Check .env file
if [ -f ".env" ]; then
    test_result 0 ".env file exists"
    
    # Check for required variables
    if grep -q "DATABASE_URL=" .env && ! grep -q "DATABASE_URL=postgresql" .env; then
        test_result 1 "DATABASE_URL not configured in .env"
    else
        test_result 0 "DATABASE_URL configured"
    fi
    
    if grep -q "SECRET_KEY=" .env && ! grep -q "SECRET_KEY=your-secret" .env; then
        test_result 0 "SECRET_KEY configured"
    else
        test_result 1 "SECRET_KEY not set (use: openssl rand -hex 32)"
    fi
    
    if grep -q "ENCRYPTION_KEY=" .env && ! grep -q "ENCRYPTION_KEY=your-encryption" .env; then
        test_result 0 "ENCRYPTION_KEY configured"
    else
        test_result 1 "ENCRYPTION_KEY not set"
    fi
else
    test_result 1 ".env file not found (copy from .env.example)"
fi

echo ""
echo "4. Checking Database Connection"
echo "--------------------------------"

# Try to connect to PostgreSQL
if [ -f ".env" ]; then
    DB_URL=$(grep "DATABASE_URL_SYNC=" .env | cut -d'=' -f2)
    
    if [ -n "$DB_URL" ]; then
        if psql "$DB_URL" -c "SELECT 1;" >/dev/null 2>&1; then
            test_result 0 "PostgreSQL connection successful"
            
            # Check if tables exist
            TABLE_COUNT=$(psql "$DB_URL" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public';" 2>/dev/null | tr -d ' ')
            if [ "$TABLE_COUNT" -gt 0 ]; then
                test_result 0 "Database tables exist ($TABLE_COUNT tables)"
            else
                test_result 1 "No tables found (run: alembic upgrade head)"
            fi
        else
            test_result 1 "Cannot connect to PostgreSQL"
        fi
    else
        test_result 1 "DATABASE_URL_SYNC not configured"
    fi
fi

echo ""
echo "5. Checking Redis Connection"
echo "-----------------------------"

# Try to connect to Redis
if [ -f ".env" ]; then
    REDIS_URL=$(grep "REDIS_URL=" .env | cut -d'=' -f2)
    
    if [ -n "$REDIS_URL" ]; then
        if redis-cli -u "$REDIS_URL" ping >/dev/null 2>&1; then
            test_result 0 "Redis connection successful"
        else
            test_result 1 "Cannot connect to Redis"
        fi
    else
        test_result 1 "REDIS_URL not configured"
    fi
fi

echo ""
echo "6. Checking Application"
echo "-----------------------"

# Check if API is running
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    test_result 0 "API server is running (http://localhost:8000)"
    
    # Check health endpoint response
    HEALTH=$(curl -s http://localhost:8000/health)
    if echo "$HEALTH" | grep -q "healthy"; then
        test_result 0 "API health check passed"
    else
        test_result 1 "API unhealthy"
    fi
else
    test_result 1 "API server not running (start: uvicorn app.main:app)"
fi

# Check if Celery worker is running (via Flower if available)
if curl -s http://localhost:5555 >/dev/null 2>&1; then
    test_result 0 "Flower monitoring UI available (http://localhost:5555)"
else
    echo -e "${YELLOW}⚠ SKIP${NC}: Flower not running (optional)"
fi

echo ""
echo "7. Checking Dependencies"
echo "------------------------"

# Check if in virtual environment
if [[ "$VIRTUAL_ENV" != "" ]]; then
    test_result 0 "Virtual environment activated"
    
    # Check key packages
    if python -c "import fastapi" 2>/dev/null; then
        test_result 0 "FastAPI installed"
    else
        test_result 1 "FastAPI not installed"
    fi
    
    if python -c "import sqlalchemy" 2>/dev/null; then
        test_result 0 "SQLAlchemy installed"
    else
        test_result 1 "SQLAlchemy not installed"
    fi
    
    if python -c "import celery" 2>/dev/null; then
        test_result 0 "Celery installed"
    else
        test_result 1 "Celery not installed"
    fi
else
    test_result 1 "Virtual environment not activated (run: source venv/bin/activate)"
fi

echo ""
echo "========================================="
echo "Test Results Summary"
echo "========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed! System is ready.${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Start API: uvicorn app.main:app --reload"
    echo "2. Start Worker: celery -A app.tasks.celery_app worker --loglevel=info"
    echo "3. Visit docs: http://localhost:8000/docs"
    exit 0
else
    echo -e "${RED}✗ Some tests failed. Please fix the issues above.${NC}"
    echo ""
    echo "Common fixes:"
    echo "1. Install dependencies: pip install -r requirements.txt"
    echo "2. Configure .env: cp .env.example .env && nano .env"
    echo "3. Start PostgreSQL: sudo systemctl start postgresql"
    echo "4. Start Redis: sudo systemctl start redis"
    echo "5. Run migrations: alembic upgrade head"
    exit 1
fi

