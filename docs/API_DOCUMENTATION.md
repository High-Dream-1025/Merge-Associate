# API Documentation

Complete API documentation for the Merge Amazon Associates Integration.

## Base URL

```
http://localhost:8000  # Development
https://api.merge.com  # Production (example)
```

## Authentication

All API requests require a `user_id` parameter to identify the user making the request.

**Future Enhancement:** Implement JWT token-based authentication for production use.

---

## Amazon Associates Endpoints

### Connect Amazon Account

Connect a user's Amazon Associates account.

**Endpoint:** `POST /api/v1/amazon/connect`

**Request Body:**
```json
{
  "user_id": "user_12345",
  "market_code": "DE",
  "associate_tag": "selinaswelt-21",
  "access_key_id": "AKIAIOSFODNN7EXAMPLE",
  "secret_access_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
  "notification_email": "user@example.com"
}
```

**Response:** `201 Created`
```json
{
  "success": true,
  "message": "Amazon Associates account connected successfully",
  "user_id": "user_12345",
  "market_code": "DE",
  "is_verified": false,
  "created_at": "2025-10-23T10:00:00Z"
}
```

### Get Account Status

Get current connection status.

**Endpoint:** `GET /api/v1/amazon/status/{user_id}`

**Response:** `200 OK`
```json
{
  "is_connected": true,
  "is_active": true,
  "is_verified": true,
  "market_code": "DE",
  "market_name": "Germany",
  "associate_tag": "sel***-21",
  "last_sync_at": "2025-10-23T02:00:00Z",
  "last_sync_status": "success",
  "sync_enabled": true
}
```

### Disconnect Account

Disconnect Amazon Associates account.

**Endpoint:** `POST /api/v1/amazon/disconnect`

**Request Body:**
```json
{
  "user_id": "user_12345",
  "confirm": true
}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Amazon Associates account disconnected"
}
```

---

## Performance Endpoints

### Get Link Performance

Get performance metrics for a specific link.

**Endpoint:** `GET /api/v1/performance/links/{link_id}`

**Query Parameters:**
- `date_from` (optional): Start date (YYYY-MM-DD)
- `date_to` (optional): End date (YYYY-MM-DD)

**Response:** `200 OK`
```json
{
  "link_id": 123,
  "short_code": "abc123",
  "merge_url": "https://merge.com/abc123",
  "amazon_asin": "B0D7W5CQQF",
  "product_title": "Kangaroo Brown Studded Cowboy Hat",
  "total_clicks": 20,
  "total_orders": 3,
  "total_revenue": "52.10",
  "total_commission": "2.10",
  "conversion_rate": "15.00",
  "epc": "0.11",
  "average_order_value": "17.37",
  "currency": "EUR",
  "instagram_post_id": 456,
  "instagram_post_url": "https://instagram.com/p/abc123",
  "created_at": "2025-10-01T00:00:00Z",
  "last_updated": "2025-10-23T00:00:00Z"
}
```

### Get All User Links Performance

Get performance for all user's links.

**Endpoint:** `GET /api/v1/performance/links`

**Query Parameters:**
- `user_id` (required): User identifier
- `date_from` (optional): Start date
- `date_to` (optional): End date
- `limit` (optional): Results per page (default: 100, max: 500)
- `offset` (optional): Pagination offset (default: 0)

**Response:** `200 OK`
```json
[
  {
    "link_id": 123,
    "short_code": "abc123",
    "total_clicks": 20,
    "total_orders": 3,
    "total_revenue": "52.10",
    "total_commission": "2.10",
    ...
  },
  ...
]
```

### Get Post Performance

Get performance for a specific Instagram post.

**Endpoint:** `GET /api/v1/performance/posts/{post_id}`

**Query Parameters:**
- `date_from` (optional): Start date
- `date_to` (optional): End date

**Response:** `200 OK`
```json
{
  "post_id": 456,
  "instagram_post_id": "CzXxX123",
  "post_type": "reel",
  "post_url": "https://instagram.com/p/CzXxX123",
  "caption": "Check out this amazing product!",
  "published_at": "2025-10-15T12:00:00Z",
  "ig_views": 11249,
  "ig_likes": 450,
  "ig_comments": 23,
  "total_clicks": 2679,
  "total_orders": 638,
  "total_revenue": "2500.00",
  "total_commission": "125.00",
  "ctr": "23.82",
  "conversion_rate": "23.81",
  "epc": "0.05",
  "link_count": 1,
  "currency": "EUR"
}
```

### Get All User Posts Performance

Get performance for all user's posts.

**Endpoint:** `GET /api/v1/performance/posts`

**Query Parameters:**
- `user_id` (required): User identifier
- `date_from` (optional): Start date
- `date_to` (optional): End date
- `sort_by` (optional): Sort criteria (`revenue`, `clicks`, `orders`, `conversion_rate`)
- `limit` (optional): Results per page
- `offset` (optional): Pagination offset

**Response:** `200 OK` - Array of post performance objects

### Get Summary Statistics

Get overall performance summary for user.

**Endpoint:** `GET /api/v1/performance/stats/{user_id}`

**Query Parameters:**
- `date_from` (optional): Start date
- `date_to` (optional): End date

**Response:** `200 OK`
```json
{
  "total_clicks": 5000,
  "total_orders": 500,
  "total_revenue": "10000.00",
  "total_commission": "500.00",
  "average_conversion_rate": "10.00",
  "average_epc": "0.10",
  "top_links": [...],
  "top_posts": [...],
  "date_from": "2025-10-01",
  "date_to": "2025-10-23",
  "currency": "EUR"
}
```

---

## Sync Endpoints

### Trigger Manual Sync

Trigger a manual data synchronization.

**Endpoint:** `POST /api/v1/sync/manual`

**Request Body:**
```json
{
  "user_id": "user_12345",
  "date_from": "2025-10-01",
  "date_to": "2025-10-23",
  "force": false
}
```

**Response:** `202 Accepted`
```json
{
  "sync_id": 0,
  "user_id": "user_12345",
  "sync_type": "manual",
  "status": "in_progress",
  "task_id": "celery-task-id-123"
}
```

### Upload CSV Report

Upload Amazon Associates performance report CSV.

**Endpoint:** `POST /api/v1/sync/upload-csv/{user_id}`

**Content-Type:** `multipart/form-data`

**Form Data:**
- `file`: CSV file

**Response:** `202 Accepted`
```json
{
  "sync_id": 0,
  "user_id": "user_12345",
  "sync_type": "manual",
  "status": "in_progress",
  "task_id": "celery-task-id-456"
}
```

### Get Sync Status

Check status of a sync operation.

**Endpoint:** `GET /api/v1/sync/status/{sync_id}`

**Response:** `200 OK`
```json
{
  "sync_id": 123,
  "user_id": "user_12345",
  "sync_type": "manual",
  "status": "success",
  "started_at": "2025-10-23T10:00:00Z",
  "completed_at": "2025-10-23T10:05:30Z",
  "duration_seconds": 330,
  "records_processed": 150,
  "records_created": 120,
  "records_updated": 30,
  "records_failed": 0,
  "error_message": null,
  "date_from": "2025-10-01T00:00:00Z",
  "date_to": "2025-10-23T00:00:00Z"
}
```

### Get Sync History

Get sync history for a user.

**Endpoint:** `GET /api/v1/sync/history/{user_id}`

**Query Parameters:**
- `limit` (optional): Results per page (default: 20, max: 100)
- `offset` (optional): Pagination offset

**Response:** `200 OK`
```json
{
  "syncs": [...],
  "total": 10,
  "page": 1,
  "page_size": 20
}
```

---

## Link Management Endpoints

### Match Link to Post

Manually match a link to an Instagram post.

**Endpoint:** `POST /api/v1/links/match/{link_id}/post/{post_id}`

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Link matched to post successfully"
}
```

### Unmatch Link

Remove link-to-post association.

**Endpoint:** `DELETE /api/v1/links/match/{link_id}`

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Link unmatched successfully"
}
```

### Auto-Match Links

Automatically match all unmatched links for a user.

**Endpoint:** `POST /api/v1/links/auto-match/{user_id}`

**Query Parameters:**
- `time_window_hours` (optional): Time window for matching (default: 24, max: 168)

**Response:** `200 OK`
```json
{
  "success": true,
  "matched": 15,
  "total_unmatched": 20,
  "message": "Matched 15 of 20 links"
}
```

### Get Unmatched Links

Get all unmatched links for a user.

**Endpoint:** `GET /api/v1/links/unmatched/{user_id}`

**Query Parameters:**
- `limit` (optional): Results limit (default: 100, max: 500)

**Response:** `200 OK`
```json
{
  "links": [
    {
      "link_id": 123,
      "short_code": "abc123",
      "merge_url": "https://merge.com/abc123",
      "amazon_asin": "B0D7W5CQQF",
      "product_title": "Product Name",
      "created_at": "2025-10-23T10:00:00Z"
    }
  ],
  "total": 5
}
```

### Get Post Suggestions

Get suggested posts for a link.

**Endpoint:** `GET /api/v1/links/suggestions/{link_id}`

**Query Parameters:**
- `limit` (optional): Number of suggestions (default: 5, max: 20)

**Response:** `200 OK`
```json
{
  "suggestions": [
    {
      "post_id": 456,
      "instagram_post_id": "CzXxX123",
      "post_type": "reel",
      "post_url": "https://instagram.com/p/CzXxX123",
      "published_at": "2025-10-15T12:00:00Z",
      "caption": "Check out this...",
      "reason": "Published 2.5 hours after link creation"
    }
  ],
  "total": 3
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "message": "An unexpected error occurred"
}
```

---

## Rate Limiting

- **General API**: 60 requests per minute per user
- **Sync Operations**: 10 requests per hour per user
- **CSV Upload**: 5 requests per hour per user

Rate limit headers included in responses:
- `X-RateLimit-Limit`
- `X-RateLimit-Remaining`
- `X-RateLimit-Reset`

---

## Webhooks (Future Feature)

Subscribe to events:
- `sync.completed` - Sync operation completed
- `performance.updated` - New performance data available
- `link.matched` - Link matched to post

---

## Client Libraries

Coming soon:
- Python SDK
- JavaScript/TypeScript SDK
- PHP SDK

---

## Support

For API support:
- Email: api-support@merge.com
- Documentation: https://docs.merge.com
- Status Page: https://status.merge.com

