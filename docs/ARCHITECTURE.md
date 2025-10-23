# Architecture Documentation

Detailed architecture documentation for the Merge Amazon Associates Integration.

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Instagram Influencer                     │
│                   (Creates Posts & Links)                    │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                      Frontend Application                    │
│              (User Interface - Not in scope)                 │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Amazon     │  │ Performance  │  │    Sync      │      │
│  │    Auth      │  │   Tracking   │  │   Service    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────┬──────────────────────┬──────────────────┬──────────┘
         │                      │                  │
         ↓                      ↓                  ↓
┌────────────────┐    ┌────────────────┐   ┌─────────────┐
│   PostgreSQL   │    │  Amazon APIs   │   │    Redis    │
│   (Database)   │    │   (PA-API 5.0) │   │  (Queue)    │
└────────────────┘    └────────────────┘   └──────┬──────┘
                                                    │
                                                    ↓
                                           ┌─────────────────┐
                                           │ Celery Workers  │
                                           │ (Background)    │
                                           └─────────────────┘
```

---

## Component Architecture

### 1. FastAPI Application Layer

**Purpose:** Handle HTTP requests and responses

**Components:**
- **API Routers**: Organized by feature (amazon, performance, sync, links)
- **Request Validation**: Pydantic schemas for all inputs
- **Response Formatting**: Consistent JSON responses
- **Error Handling**: Global exception handlers
- **CORS Middleware**: Cross-origin resource sharing

**Key Files:**
- `app/main.py` - Application entry point
- `app/api/*.py` - API route handlers

### 2. Service Layer

**Purpose:** Business logic and orchestration

**Services:**

#### Amazon Auth Service (`app/services/amazon_auth.py`)
- Credential management (CRUD operations)
- Encryption/decryption of sensitive data
- Credential verification
- Account status tracking

#### Amazon API Service (`app/services/amazon_api.py`)
- Product Advertising API client
- Reports API integration
- CSV parsing
- Product data enrichment

#### Performance Service (`app/services/performance.py`)
- Link performance aggregation
- Post performance calculation
- Summary statistics
- Time-series data queries

#### Sync Service (`app/services/sync_service.py`)
- Data synchronization orchestration
- CSV import processing
- Post performance recalculation
- Sync logging

#### Link Matcher Service (`app/services/link_matcher.py`)
- Timestamp-based matching
- ASIN-based matching
- Manual matching
- Auto-matching algorithms

### 3. Data Layer

**Purpose:** Data persistence and retrieval

**Database Schema:**

```sql
amazon_credentials
├── id (PK)
├── user_id (Indexed)
├── market_code
├── associate_tag (Encrypted)
├── access_key_id (Encrypted)
├── secret_access_key (Encrypted)
├── is_active
├── is_verified
└── last_sync_at

merge_links
├── id (PK)
├── user_id (Indexed)
├── short_code (Unique)
├── destination_url
├── amazon_asin (Indexed)
├── instagram_post_id (FK)
└── created_at

instagram_posts
├── id (PK)
├── user_id (Indexed)
├── instagram_post_id (Unique)
├── post_type
├── post_url
├── published_at
└── ig_views, ig_likes, ig_comments

link_performance
├── id (PK)
├── link_id (FK, Indexed)
├── user_id (Indexed)
├── report_date (Indexed)
├── clicks, orders, items_ordered
├── revenue, commission
└── conversion_rate, epc

post_performance
├── id (PK)
├── post_id (FK, Indexed)
├── user_id (Indexed)
├── report_date (Indexed)
├── total_clicks, total_orders
├── total_revenue, total_commission
└── conversion_rate, ctr, epc

sync_logs
├── id (PK)
├── user_id (Indexed)
├── sync_type, status
├── started_at, completed_at
└── records_processed, records_created
```

**Indexes:**
- `user_id` on all tables for fast user queries
- `report_date` for time-series queries
- `link_id + report_date` unique constraint
- `post_id + report_date` unique constraint

### 4. Background Task Layer

**Purpose:** Asynchronous processing

**Components:**

#### Celery Workers
- **Task Queue**: Redis-backed task queue
- **Scheduled Tasks**: Celery Beat for cron jobs
- **Task Monitoring**: Flower UI

**Tasks:**
1. `sync_user_data` - Sync Amazon data for user
2. `scheduled_sync_all_users` - Daily sync all users
3. `import_csv_for_user` - Process CSV upload
4. `enrich_links_with_product_data` - Fetch product info

**Scheduling:**
- Daily sync at 2 AM UTC
- Configurable via `SYNC_SCHEDULE_CRON`

### 5. Utilities Layer

**Purpose:** Common utilities and helpers

**Components:**
- **Encryption Service**: AES-256 encryption for credentials
- **Amazon Link Processor**: ASIN extraction, URL cleaning
- **Configuration**: Environment-based settings

---

## Data Flow

### User Connects Amazon Account

```
1. User → POST /api/v1/amazon/connect
2. API validates request (Pydantic)
3. AmazonAuthService encrypts credentials
4. Credentials saved to PostgreSQL
5. (Optional) Verify credentials via PA-API
6. Return success response
```

### CSV Upload and Processing

```
1. User → POST /api/v1/sync/upload-csv/{user_id}
2. API receives file upload
3. Trigger Celery task: import_csv_for_user
4. Task runs asynchronously:
   a. Parse CSV rows
   b. Match to existing links (by ASIN)
   c. Create/update link_performance records
   d. Calculate metrics (conversion rate, EPC)
   e. Recalculate post_performance
5. User → GET /api/v1/sync/status/{sync_id}
6. Return processing status
```

### Performance Query

```
1. User → GET /api/v1/performance/posts?user_id=X
2. PerformanceService queries:
   a. Get user's posts from instagram_posts
   b. Join with post_performance
   c. Aggregate metrics
   d. Sort by revenue
3. Return formatted results
4. Frontend displays dashboard
```

### Automatic Link Matching

```
1. User → POST /api/v1/links/auto-match/{user_id}
2. LinkMatcherService:
   a. Get all unmatched links
   b. For each link:
      - Find posts in time window
      - Calculate time delta
      - Pick closest match
   c. Update link.instagram_post_id
3. Return match count
```

### Scheduled Daily Sync

```
1. Celery Beat triggers at 2 AM
2. scheduled_sync_all_users task:
   a. Get all active credentials
   b. For each user:
      - Sync last 7 days
      - Update sync_logs
      - Update credential.last_sync_at
   c. Send notifications (if configured)
3. Log results
```

---

## Security Architecture

### Credential Encryption

**Algorithm:** Fernet (AES-256 in CBC mode)

**Process:**
```python
1. Generate encryption key (stored in env)
2. Plaintext credential → encrypt() → Ciphertext
3. Store ciphertext in database
4. Retrieve ciphertext → decrypt() → Plaintext
5. Use plaintext for API calls
6. Discard plaintext after use
```

**Key Management:**
- Encryption key stored in environment variables
- Never committed to version control
- Rotated periodically in production
- Each deployment has unique key

### API Security

1. **CORS**: Configured allowed origins
2. **Rate Limiting**: (To implement) 60 req/min
3. **Input Validation**: Pydantic schemas validate all inputs
4. **SQL Injection**: SQLAlchemy ORM prevents injection
5. **Authentication**: (To implement) JWT tokens

### Data Privacy

- **Credentials**: Encrypted at rest
- **PII**: Email addresses stored securely
- **Audit Logs**: All sync operations logged
- **GDPR Compliance**: User data deletion support

---

## Scalability

### Horizontal Scaling

**API Layer:**
- Stateless FastAPI servers
- Deploy multiple instances behind load balancer
- Each instance connects to shared PostgreSQL and Redis

**Worker Layer:**
- Multiple Celery workers
- Task distribution via Redis queue
- Auto-scale based on queue depth

### Database Optimization

**Indexes:**
- All foreign keys indexed
- Composite indexes on frequently queried columns
- Covering indexes for common queries

**Partitioning:**
- Time-series tables partitioned by date
- Improves query performance
- Easier archival of old data

**Caching:**
- Redis for frequently accessed data
- Cache invalidation on updates
- TTL-based expiration

### Performance Targets

- **API Response Time**: < 200ms (p95)
- **Sync Processing**: 1000 records/minute
- **Concurrent Users**: 10,000+
- **Database**: 100 million+ performance records

---

## Monitoring and Observability

### Logging

**Structured Logging:**
```python
logger.info("User connected", extra={
    "user_id": user_id,
    "market": market_code,
    "timestamp": datetime.utcnow()
})
```

**Log Levels:**
- ERROR: Failures requiring attention
- WARNING: Recoverable issues
- INFO: Important events
- DEBUG: Detailed debugging (dev only)

### Metrics

**Application Metrics:**
- Request count by endpoint
- Response time percentiles
- Error rate
- Active connections

**Business Metrics:**
- Connected users
- Daily sync count
- Total revenue tracked
- Performance data freshness

**System Metrics:**
- CPU usage
- Memory usage
- Database connections
- Queue depth

### Monitoring Tools

- **Sentry**: Error tracking and alerting
- **Flower**: Celery task monitoring
- **PostgreSQL**: pg_stat_statements for query analysis
- **Prometheus**: (To implement) Metrics collection
- **Grafana**: (To implement) Dashboards

### Health Checks

```
GET /health
→ Database connectivity
→ Redis connectivity
→ Celery worker status
→ Recent sync success rate
```

---

## Deployment Architecture

### Development

```
Local Machine
├── FastAPI (localhost:8000)
├── PostgreSQL (localhost:5432)
├── Redis (localhost:6379)
└── Celery Worker (local process)
```

### Staging

```
Docker Compose
├── API Container (x1)
├── Worker Container (x1)
├── PostgreSQL Container
└── Redis Container
```

### Production (Recommended)

```
AWS/Cloud Provider
├── Load Balancer (ALB/ELB)
├── API Containers (x3+, auto-scaling)
│   └── ECS/Kubernetes
├── Worker Containers (x2+)
│   └── ECS/Kubernetes
├── RDS PostgreSQL (Multi-AZ)
├── ElastiCache Redis (Cluster mode)
└── S3 (CSV uploads, backups)
```

**Additional Services:**
- CloudWatch for logs and metrics
- Route 53 for DNS
- ACM for SSL certificates
- CloudFront for CDN (optional)

---

## Technology Stack

### Backend
- **Framework**: FastAPI 0.109
- **Language**: Python 3.11
- **Async**: asyncio, asyncpg
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic 2.5

### Database
- **Primary**: PostgreSQL 14+
- **Cache/Queue**: Redis 6+
- **Migrations**: Alembic 1.13

### Background Tasks
- **Queue**: Celery 5.3
- **Broker**: Redis
- **Scheduler**: Celery Beat
- **Monitoring**: Flower 2.0

### External APIs
- **Amazon PA-API**: Product data
- **Amazon Reports**: Performance data (CSV)

### Security
- **Encryption**: Cryptography (Fernet)
- **Hashing**: Passlib (bcrypt)
- **JWT**: python-jose

### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose / Kubernetes
- **CI/CD**: GitHub Actions / GitLab CI
- **Monitoring**: Sentry, Prometheus, Grafana

---

## Future Enhancements

### Phase 2
- [ ] JWT authentication
- [ ] Rate limiting middleware
- [ ] WebSocket support for real-time updates
- [ ] GraphQL API
- [ ] Automated browser scraping for reports

### Phase 3
- [ ] Machine learning for conversion prediction
- [ ] Automated A/B testing recommendations
- [ ] Multi-tenant architecture
- [ ] White-label solution
- [ ] Mobile app integration

### Phase 4
- [ ] Expand to other affiliate networks (CJ, ShareASale)
- [ ] Influencer marketplace
- [ ] Campaign management
- [ ] Automated content optimization

---

## Contributing

See architecture decisions in `/docs/adr/` (Architecture Decision Records)

For questions or discussions about architecture:
- Email: architects@merge.com
- Slack: #architecture-discussion

