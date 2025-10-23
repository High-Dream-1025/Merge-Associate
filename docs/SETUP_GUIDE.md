# Setup Guide

Complete setup guide for the Merge Amazon Associates Integration.

## Prerequisites

Before you begin, ensure you have:

- Python 3.11 or higher
- PostgreSQL 14 or higher
- Redis 6 or higher
- Amazon Associates account
- Amazon Product Advertising API access (optional but recommended)

---

## Quick Start with Docker

The fastest way to get started is using Docker:

```bash
# 1. Clone the repository
git clone <repository-url>
cd Merge-AmazonAssociate

# 2. Create environment file
cp .env.example .env

# 3. Edit .env with your settings
nano .env

# 4. Start all services
docker-compose up -d

# 5. Run database migrations
docker-compose exec api alembic upgrade head

# 6. Check health
curl http://localhost:8000/health
```

Services will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Flower (Celery Monitor)**: http://localhost:5555

---

## Manual Installation

### Step 1: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip postgresql redis-server
```

**macOS:**
```bash
brew install python@3.11 postgresql@15 redis
brew services start postgresql
brew services start redis
```

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate it
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure PostgreSQL

```bash
# Start PostgreSQL
sudo systemctl start postgresql  # Linux
# or
brew services start postgresql  # macOS

# Create database and user
sudo -u postgres psql

CREATE DATABASE merge_amazon;
CREATE USER merge_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE merge_amazon TO merge_user;
\q
```

### Step 4: Configure Redis

```bash
# Start Redis
sudo systemctl start redis  # Linux
# or
brew services start redis  # macOS

# Test connection
redis-cli ping
# Should return: PONG
```

### Step 5: Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit with your settings
nano .env
```

**Required settings:**
```ini
# Database
DATABASE_URL=postgresql+asyncpg://merge_user:your_password@localhost:5432/merge_amazon
DATABASE_URL_SYNC=postgresql://merge_user:your_password@localhost:5432/merge_amazon

# Redis
REDIS_URL=redis://localhost:6379/0

# Security - GENERATE NEW KEYS!
SECRET_KEY=your-secret-key-here-use-openssl-rand-hex-32
ENCRYPTION_KEY=your-encryption-key-use-python-cryptography

# Amazon PA-API (optional)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
```

**Generate secure keys:**
```bash
# For SECRET_KEY
openssl rand -hex 32

# For ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Step 6: Initialize Database

```bash
# Run migrations
alembic upgrade head

# Verify tables created
psql -U merge_user -d merge_amazon -c "\dt"
```

### Step 7: Start Services

**Terminal 1 - API Server:**
```bash
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Celery Worker:**
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

**Terminal 3 - Celery Beat (Scheduler):**
```bash
celery -A app.tasks.celery_app beat --loglevel=info
```

**Terminal 4 - Flower (Optional - Monitoring):**
```bash
celery -A app.tasks.celery_app flower --port=5555
```

### Step 8: Verify Installation

```bash
# Check API health
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","version":"1.0.0","environment":"development"}

# Check API docs
open http://localhost:8000/docs
```

---

## Getting Amazon API Credentials

### Amazon Associates Account

1. **Sign up for Amazon Associates:**
   - Visit: https://affiliate-program.amazon.com/
   - Complete registration for your market (US, DE, UK, etc.)
   - Get approved (may take 24-48 hours)

2. **Get your Associate Tag:**
   - Log in to Associates Central
   - Navigate to "Tools" → "Link Builder"
   - Your tag looks like: `yourname-20` or `yourname-21`
   - **Save this** - you'll need it for the API

### Product Advertising API (PA-API 5.0)

**Important:** PA-API access requires an approved Associates account with recent sales or significant traffic.

1. **Request PA-API Access:**
   - Log in to Associates Central
   - Go to "Tools" → "Product Advertising API"
   - Click "Request Access" or "Sign Up"
   - Accept terms and conditions

2. **Get API Credentials:**
   - Once approved, go to "Security Credentials"
   - Or visit: https://affiliate-program.amazon.com/assoc_credentials/home
   - Generate Access Key ID and Secret Access Key
   - **Save immediately** - secret key shown only once!

3. **API Access Requirements:**
   - At least 3 qualified sales in the last 180 days, OR
   - Significant traffic to affiliate links
   - If denied, keep promoting and reapply later

### If You Don't Have PA-API Access

**Don't worry!** The system works without PA-API:

- **CSV Upload**: Manually upload performance reports (fully supported)
- **Product Info**: You can manually enter product titles and images
- **Performance Tracking**: Works perfectly with CSV data

PA-API is only used for:
- Automatic product information enrichment (title, image, price)
- Credential verification

---

## Configuration Options

### Sync Schedule

Edit `.env` to change sync timing:
```ini
# Daily at 2 AM UTC
SYNC_SCHEDULE_CRON=0 2 * * *

# Every 6 hours
SYNC_SCHEDULE_CRON=0 */6 * * *

# Twice daily (2 AM and 2 PM)
SYNC_SCHEDULE_CRON=0 2,14 * * *
```

### Historical Data Import

```ini
# Import last 90 days on first sync (default)
HISTORICAL_DAYS_IMPORT=90

# Import last 30 days
HISTORICAL_DAYS_IMPORT=30

# Import last year
HISTORICAL_DAYS_IMPORT=365
```

### Supported Markets

```ini
# Set default market in .env (optional)
DEFAULT_MARKET=DE
```

Supported markets:
- `US` - United States (amazon.com)
- `DE` - Germany (amazon.de)
- `UK` - United Kingdom (amazon.co.uk)
- `FR` - France (amazon.fr)
- `ES` - Spain (amazon.es)
- `IT` - Italy (amazon.it)
- `CA` - Canada (amazon.ca)
- `JP` - Japan (amazon.co.jp)

---

## Testing the Installation

### Test 1: Connect Amazon Account

```bash
curl -X POST http://localhost:8000/api/v1/amazon/connect \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test_user",
    "market_code": "DE",
    "associate_tag": "yourname-21",
    "notification_email": "you@example.com"
  }'
```

### Test 2: Check Connection Status

```bash
curl http://localhost:8000/api/v1/amazon/status/test_user
```

### Test 3: Upload Test CSV

Create `test_report.csv`:
```csv
Date,Clicks,Orders,Revenue,Commission
2025-10-23,10,2,50.00,2.50
2025-10-22,15,3,75.00,3.75
```

Upload:
```bash
curl -X POST http://localhost:8000/api/v1/sync/upload-csv/test_user \
  -F "file=@test_report.csv"
```

---

## Production Deployment

### Security Checklist

- [ ] Change all default passwords
- [ ] Generate new SECRET_KEY and ENCRYPTION_KEY
- [ ] Set `DEBUG=False`
- [ ] Use managed PostgreSQL (AWS RDS, DigitalOcean, etc.)
- [ ] Use managed Redis (AWS ElastiCache, Redis Cloud, etc.)
- [ ] Enable HTTPS (use nginx reverse proxy)
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Set up monitoring (Sentry)
- [ ] Configure backups
- [ ] Use environment-specific .env files

### Recommended Architecture

```
Internet
   ↓
Load Balancer (AWS ALB, nginx)
   ↓
FastAPI Containers (multiple instances)
   ↓
PostgreSQL (AWS RDS, managed)
   ↓
Redis (AWS ElastiCache, managed)
   ↓
Celery Workers (separate instances)
```

### Environment Variables for Production

```ini
ENVIRONMENT=production
DEBUG=False
CORS_ORIGINS=https://yourdomain.com
SENTRY_DSN=your-sentry-dsn
```

---

## Troubleshooting

### Database Connection Errors

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check connection
psql -U merge_user -d merge_amazon

# Check DATABASE_URL in .env
# Make sure format is correct:
# postgresql+asyncpg://user:pass@host:port/db
```

### Redis Connection Errors

```bash
# Check Redis is running
sudo systemctl status redis

# Test connection
redis-cli ping

# Check REDIS_URL in .env
```

### Import Errors

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Check Python version
python --version  # Should be 3.11+
```

### Celery Not Processing Tasks

```bash
# Check worker is running
celery -A app.tasks.celery_app inspect active

# Check Redis connection
redis-cli ping

# Restart worker
# Kill existing worker, then:
celery -A app.tasks.celery_app worker --loglevel=info
```

### Migration Errors

```bash
# Check current migration
alembic current

# Show migration history
alembic history

# Rollback one version
alembic downgrade -1

# Upgrade to latest
alembic upgrade head
```

---

## Getting Help

- **Documentation**: Check `/docs` endpoint when server is running
- **Logs**: Check application logs in `logs/` directory
- **Issues**: Open an issue on GitHub
- **Email**: support@merge.com

---

## Next Steps

1. **Connect Your Amazon Account**: Use the `/api/v1/amazon/connect` endpoint
2. **Upload Performance Data**: Upload your first CSV report
3. **Create Links**: Start creating Merge links with affiliate tags
4. **Match to Posts**: Associate links with Instagram posts
5. **View Performance**: Check the dashboard and analytics

**Happy tracking! 🚀**

