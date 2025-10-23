"""Performance tracking API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.schemas.performance import (
    LinkPerformanceResponse,
    PostPerformanceResponse,
    PerformanceStatsResponse
)
from app.services.performance import PerformanceService

router = APIRouter(prefix="/api/v1/performance", tags=["Performance"])


@router.get("/links/{link_id}", response_model=LinkPerformanceResponse)
async def get_link_performance(
    link_id: int,
    date_from: Optional[date] = Query(None, description="Start date for metrics"),
    date_to: Optional[date] = Query(None, description="End date for metrics"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance metrics for a specific link
    
    Returns aggregated performance data including:
    - Total clicks
    - Total orders (conversions)
    - Revenue and commission
    - Conversion rate and EPC
    
    **Optional date filters** allow you to view performance for a specific time period.
    """
    service = PerformanceService(db)
    performance = await service.get_link_performance(link_id, date_from, date_to)
    
    if not performance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Link not found"
        )
    
    return performance


@router.get("/links", response_model=List[LinkPerformanceResponse])
async def get_user_links_performance(
    user_id: str = Query(..., description="User identifier"),
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    limit: int = Query(100, ge=1, le=500, description="Number of results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance for all user's links
    
    Returns a list of all links with their performance metrics.
    Supports pagination and date filtering.
    """
    service = PerformanceService(db)
    return await service.get_links_performance_by_user(
        user_id, date_from, date_to, limit, offset
    )


@router.get("/posts/{post_id}", response_model=PostPerformanceResponse)
async def get_post_performance(
    post_id: int,
    date_from: Optional[date] = Query(None, description="Start date for metrics"),
    date_to: Optional[date] = Query(None, description="End date for metrics"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance metrics for a specific Instagram post
    
    Returns aggregated performance from all links associated with this post:
    - Total clicks across all links
    - Total orders
    - Total revenue and commission
    - CTR (if post views available)
    - Conversion rate
    """
    service = PerformanceService(db)
    performance = await service.get_post_performance(post_id, date_from, date_to)
    
    if not performance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return performance


@router.get("/posts", response_model=List[PostPerformanceResponse])
async def get_user_posts_performance(
    user_id: str = Query(..., description="User identifier"),
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    sort_by: str = Query("revenue", description="Sort by: revenue, clicks, orders, conversion_rate"),
    limit: int = Query(100, ge=1, le=500, description="Number of results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get performance for all user's Instagram posts
    
    Returns a list of all posts with their aggregated performance metrics.
    
    **Sort options:**
    - `revenue`: Sort by total revenue (default)
    - `clicks`: Sort by total clicks
    - `orders`: Sort by total orders
    - `conversion_rate`: Sort by conversion rate
    
    **Use this endpoint to find top-performing posts!**
    """
    service = PerformanceService(db)
    return await service.get_posts_performance_by_user(
        user_id, date_from, date_to, sort_by, limit, offset
    )


@router.get("/stats/{user_id}", response_model=PerformanceStatsResponse)
async def get_user_stats(
    user_id: str,
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get summary statistics for user
    
    Returns overall performance metrics including:
    - Total clicks, orders, revenue, commission
    - Average conversion rate and EPC
    - Top 5 performing links
    - Top 5 performing posts
    
    **Perfect for dashboard overview!**
    """
    service = PerformanceService(db)
    return await service.get_summary_stats(user_id, date_from, date_to)

