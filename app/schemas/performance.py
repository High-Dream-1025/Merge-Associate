"""Performance tracking schemas"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class LinkPerformanceResponse(BaseModel):
    """Performance metrics for a single link"""
    
    link_id: int
    short_code: str
    merge_url: str
    amazon_asin: Optional[str] = None
    product_title: Optional[str] = None
    
    # Aggregate metrics (all time or date range)
    total_clicks: int = 0
    total_orders: int = 0
    total_revenue: Decimal = Decimal('0.00')
    total_commission: Decimal = Decimal('0.00')
    
    # Calculated metrics
    conversion_rate: Optional[Decimal] = None
    epc: Optional[Decimal] = None  # Earnings per click
    average_order_value: Optional[Decimal] = None
    
    # Currency
    currency: str = "USD"
    
    # Instagram post association
    instagram_post_id: Optional[int] = None
    instagram_post_url: Optional[str] = None
    
    # Metadata
    created_at: datetime
    last_updated: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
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
                "created_at": "2025-10-01T00:00:00Z"
            }
        }


class PostPerformanceResponse(BaseModel):
    """Performance metrics for an Instagram post"""
    
    post_id: int
    instagram_post_id: str
    post_type: str
    post_url: Optional[str] = None
    caption: Optional[str] = None
    published_at: datetime
    
    # Instagram metrics
    ig_views: Optional[int] = None
    ig_likes: Optional[int] = None
    ig_comments: Optional[int] = None
    
    # Affiliate metrics (aggregated from all links in post)
    total_clicks: int = 0
    total_orders: int = 0
    total_revenue: Decimal = Decimal('0.00')
    total_commission: Decimal = Decimal('0.00')
    
    # Calculated metrics
    ctr: Optional[Decimal] = None  # Click-through rate (clicks/views)
    conversion_rate: Optional[Decimal] = None  # Orders/clicks
    epc: Optional[Decimal] = None
    
    # Links in this post
    link_count: int = 0
    
    # Currency
    currency: str = "USD"
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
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
        }


class PerformanceStatsResponse(BaseModel):
    """Summary statistics for performance"""
    
    total_clicks: int = 0
    total_orders: int = 0
    total_revenue: Decimal = Decimal('0.00')
    total_commission: Decimal = Decimal('0.00')
    
    average_conversion_rate: Optional[Decimal] = None
    average_epc: Optional[Decimal] = None
    
    # Top performers
    top_links: List[LinkPerformanceResponse] = []
    top_posts: List[PostPerformanceResponse] = []
    
    # Date range
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    
    currency: str = "USD"


class DailyPerformance(BaseModel):
    """Performance for a specific date"""
    
    date: date
    clicks: int = 0
    orders: int = 0
    revenue: Decimal = Decimal('0.00')
    commission: Decimal = Decimal('0.00')
    conversion_rate: Optional[Decimal] = None
    
    class Config:
        from_attributes = True


class PerformanceTimeSeriesResponse(BaseModel):
    """Time series performance data"""
    
    data: List[DailyPerformance]
    total_clicks: int
    total_orders: int
    total_revenue: Decimal
    total_commission: Decimal
    currency: str = "USD"

