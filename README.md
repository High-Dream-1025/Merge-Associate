# Merge Amazon Associates Integration 🚀

> **Complete Amazon Associates performance tracking for Instagram influencers**

An affiliate link management and performance tracking system for Instagram influencers using Amazon Associates. Track revenue, optimize content, and understand which posts make money.

## 🎯 Overview

This system allows Instagram influencers to:
- Connect their Amazon Associates account
- Track performance of affiliate links (clicks, revenue, commissions)
- See which Instagram posts/reels generate the most revenue
- Automatically sync data daily from Amazon
- Support multiple Amazon marketplaces (US, DE, UK, etc.)

## 🏗️ Architecture

```
┌─────────────────┐
│   Frontend UI   │
└────────┬────────┘
         │
    ┌────▼─────┐
    │ FastAPI  │
    │ Backend  │
    └────┬─────┘
         │
    ┌────▼──────────────────────┐
    │                           │
┌───▼────┐            ┌────────▼─────────┐
│ PostgreSQL │            │ Amazon Associates │
│ Database   │            │ APIs             │
└────────────┘            └──────────────────┘
         │
    ┌────▼─────┐
    │ Celery   │
    │ Worker   │
    │ (Sync)   │
    └──────────┘
```

## 📦 Features

### ✅ Amazon Associates Authentication
- Multi-market support (US, DE, UK, FR, ES, IT, CA, etc.)
- Secure encrypted credential storage
- OAuth-style token management
- Easy 2-minute setup process

### 📊 Performance Tracking - Link Level
- Total Clicks
- Orders (Conversions)
- Revenue (Direct + Indirect)
- Commission
- Conversion Rate %

### 📱 Performance Tracking - Post Level
- Automatic link-to-post matching
- Revenue by Instagram post/reel
- Conversion rate by content type
- Top-performing posts ranking

### 🔄 Data Synchronization
- Automatic daily sync at 2 AM
- Manual sync on-demand
- Historical data import (90 days)
- Robust error handling
- API rate limit management

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 6+
- Amazon Associates Account
- Amazon Product Advertising API credentials

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd Merge-AmazonAssociate
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. **Initialize database**
```bash
alembic upgrade head
```

6. **Start the application**
```bash
# Start API server
uvicorn app.main:app --reload --port 8000

# Start Celery worker (in another terminal)
celery -A app.tasks.celery_app worker --loglevel=info

# Start Celery beat scheduler (in another terminal)
celery -A app.tasks.celery_app beat --loglevel=info
```

### Amazon API Setup

#### 1. Product Advertising API (PA-API 5.0)

1. Go to [Amazon Associates](https://affiliate-program.amazon.com/)
2. Navigate to Tools → Product Advertising API
3. Request access if you haven't already
4. Once approved, get your:
   - Access Key ID
   - Secret Access Key
   - Associate Tag (Tracking ID)

#### 2. Amazon Associates Reports

Amazon doesn't have a public REST API for reports, so we use:
- **Option A**: Screen scraping (automated browser) - Complex but works
- **Option B**: Manual CSV upload - Simple but requires user action
- **Option C**: Amazon Attribution API - If available for your account

This implementation uses **Option B** initially, with plans for Option A.

## 📚 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
```http
POST /api/v1/amazon/connect
POST /api/v1/amazon/disconnect
GET /api/v1/amazon/status
```

#### Performance Data
```http
GET /api/v1/performance/links
GET /api/v1/performance/links/{link_id}
GET /api/v1/performance/posts
GET /api/v1/performance/posts/{post_id}
```

#### Sync
```http
POST /api/v1/sync/manual
GET /api/v1/sync/status
```

## 🗄️ Database Schema

### Core Tables

**amazon_credentials**
- User credentials (encrypted)
- Market/region settings
- Associate tags per market

**merge_links**
- Instagram affiliate links
- Associated products
- Creation timestamps

**instagram_posts**
- Post/reel metadata
- Publishing dates
- Post types

**link_performance**
- Clicks, orders, revenue
- Time-series data
- Attribution tracking

**post_performance**
- Aggregated metrics per post
- Calculated daily

## 🔐 Security

- **Encryption**: All Amazon credentials encrypted at rest using Fernet (AES-256)
- **Authentication**: JWT tokens for API access
- **HTTPS**: Required in production
- **Rate Limiting**: Applied to all endpoints
- **Input Validation**: Pydantic models for all requests

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_amazon_api.py
```

## 🔧 Configuration

### Supported Amazon Markets

| Market | Code | Domain |
|--------|------|--------|
| United States | US | amazon.com |
| Germany | DE | amazon.de |
| United Kingdom | UK | amazon.co.uk |
| France | FR | amazon.fr |
| Spain | ES | amazon.es |
| Italy | IT | amazon.it |
| Canada | CA | amazon.ca |
| Japan | JP | amazon.co.jp |

### Environment Variables

See `.env.example` for all configuration options.

## 📈 Monitoring

- **Health Check**: `GET /health`
- **Metrics**: `GET /metrics` (Prometheus-compatible)
- **Sync Status**: Check Celery Flower UI at http://localhost:5555

## 🐛 Troubleshooting

### Common Issues

**Database Connection Error**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -h localhost -U user -d merge_amazon
```

**Redis Connection Error**
```bash
# Check Redis is running
redis-cli ping

# Should return: PONG
```

**Amazon API Errors**
- Verify your API credentials in `.env`
- Check you have PA-API access approved
- Ensure your Associate account is active

## 🚦 Deployment

### Production Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Use strong `SECRET_KEY` and `ENCRYPTION_KEY`
- [ ] Configure proper DATABASE_URL (managed PostgreSQL)
- [ ] Set up Redis (managed service recommended)
- [ ] Configure CORS_ORIGINS
- [ ] Enable HTTPS
- [ ] Set up Sentry for error tracking
- [ ] Configure backup strategy
- [ ] Set up monitoring alerts

### Docker Deployment

```bash
docker-compose up -d
```

## 📞 Support

For issues or questions, please open an issue in the repository.

## 📄 License

Proprietary - All rights reserved

## 🙏 Acknowledgments

- Inspired by [Lasso Performance Tracking](https://getlasso.co/features/performance/)
- Built for Instagram creators and Amazon influencers

