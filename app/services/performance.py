"""Performance tracking and reporting service"""

import logging
from typing import List, Optional, Dict
from datetime import date, datetime, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, desc
from sqlalchemy.orm import selectinload

from app.models.merge_link import MergeLink
from app.models.instagram_post import InstagramPost
from app.models.link_performance import LinkPerformance
from app.models.post_performance import PostPerformance
from app.schemas.performance import (
    LinkPerformanceResponse,
    PostPerformanceResponse,
    PerformanceStatsResponse,
    DailyPerformance
)

logger = logging.getLogger(__name__)


class PerformanceService:
    """Service for querying and calculating performance metrics"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_link_performance(
        self,
        link_id: int,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Optional[LinkPerformanceResponse]:
        """
        Get aggregated performance for a specific link
        
        Args:
            link_id: Link ID
            date_from: Start date (optional)
            date_to: End date (optional)
            
        Returns:
            Performance response or None
        """
        try:
            # Get link with post relationship
            link_result = await self.db.execute(
                select(MergeLink)
                .options(selectinload(MergeLink.instagram_post))
                .where(MergeLink.id == link_id)
            )
            link = link_result.scalars().first()
            
            if not link:
                return None
            
            # Build query for performance data
            query = select(
                func.sum(LinkPerformance.clicks).label('total_clicks'),
                func.sum(LinkPerformance.orders).label('total_orders'),
                func.sum(LinkPerformance.revenue).label('total_revenue'),
                func.sum(LinkPerformance.commission).label('total_commission'),
                func.max(LinkPerformance.currency).label('currency'),
                func.max(LinkPerformance.updated_at).label('last_updated')
            ).where(LinkPerformance.link_id == link_id)
            
            # Add date filters if provided
            if date_from:
                query = query.where(LinkPerformance.report_date >= date_from)
            if date_to:
                query = query.where(LinkPerformance.report_date <= date_to)
            
            result = await self.db.execute(query)
            perf_data = result.first()
            
            # Calculate metrics
            total_clicks = perf_data.total_clicks or 0
            total_orders = perf_data.total_orders or 0
            total_revenue = Decimal(str(perf_data.total_revenue or 0))
            total_commission = Decimal(str(perf_data.total_commission or 0))
            
            conversion_rate = None
            if total_clicks > 0:
                conversion_rate = Decimal(total_orders) / Decimal(total_clicks) * 100
            
            epc = None
            if total_clicks > 0:
                epc = total_commission / Decimal(total_clicks)
            
            average_order_value = None
            if total_orders > 0:
                average_order_value = total_revenue / Decimal(total_orders)
            
            # Build response
            return LinkPerformanceResponse(
                link_id=link.id,
                short_code=link.short_code,
                merge_url=link.merge_url,
                amazon_asin=link.amazon_asin,
                product_title=link.product_title,
                total_clicks=total_clicks,
                total_orders=total_orders,
                total_revenue=total_revenue,
                total_commission=total_commission,
                conversion_rate=conversion_rate.quantize(Decimal('0.01')) if conversion_rate else None,
                epc=epc.quantize(Decimal('0.01')) if epc else None,
                average_order_value=average_order_value.quantize(Decimal('0.01')) if average_order_value else None,
                currency=perf_data.currency or 'USD',
                instagram_post_id=link.instagram_post_id,
                instagram_post_url=link.instagram_post.post_url if link.instagram_post else None,
                created_at=link.created_at,
                last_updated=perf_data.last_updated
            )
            
        except Exception as e:
            logger.error(f"Error getting link performance: {e}")
            return None
    
    async def get_links_performance_by_user(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[LinkPerformanceResponse]:
        """
        Get performance for all user's links
        
        Args:
            user_id: User identifier
            date_from: Start date (optional)
            date_to: End date (optional)
            limit: Number of results
            offset: Pagination offset
            
        Returns:
            List of link performance responses
        """
        try:
            # Get user's links
            links_result = await self.db.execute(
                select(MergeLink)
                .where(MergeLink.user_id == user_id)
                .options(selectinload(MergeLink.instagram_post))
                .limit(limit)
                .offset(offset)
            )
            links = links_result.scalars().all()
            
            # Get performance for each link
            performances = []
            for link in links:
                perf = await self.get_link_performance(link.id, date_from, date_to)
                if perf:
                    performances.append(perf)
            
            return performances
            
        except Exception as e:
            logger.error(f"Error getting user links performance: {e}")
            return []
    
    async def get_post_performance(
        self,
        post_id: int,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Optional[PostPerformanceResponse]:
        """
        Get aggregated performance for a specific Instagram post
        
        Args:
            post_id: Post ID
            date_from: Start date (optional)
            date_to: End date (optional)
            
        Returns:
            Performance response or None
        """
        try:
            # Get post
            post_result = await self.db.execute(
                select(InstagramPost).where(InstagramPost.id == post_id)
            )
            post = post_result.scalars().first()
            
            if not post:
                return None
            
            # Build query for performance data
            query = select(
                func.sum(PostPerformance.total_clicks).label('total_clicks'),
                func.sum(PostPerformance.total_orders).label('total_orders'),
                func.sum(PostPerformance.total_revenue).label('total_revenue'),
                func.sum(PostPerformance.total_commission).label('total_commission'),
                func.max(PostPerformance.link_count).label('link_count'),
                func.max(PostPerformance.currency).label('currency')
            ).where(PostPerformance.post_id == post_id)
            
            # Add date filters if provided
            if date_from:
                query = query.where(PostPerformance.report_date >= date_from)
            if date_to:
                query = query.where(PostPerformance.report_date <= date_to)
            
            result = await self.db.execute(query)
            perf_data = result.first()
            
            # Calculate metrics
            total_clicks = perf_data.total_clicks or 0
            total_orders = perf_data.total_orders or 0
            total_revenue = Decimal(str(perf_data.total_revenue or 0))
            total_commission = Decimal(str(perf_data.total_commission or 0))
            
            ctr = None
            if post.ig_views and post.ig_views > 0:
                ctr = Decimal(total_clicks) / Decimal(post.ig_views) * 100
            
            conversion_rate = None
            if total_clicks > 0:
                conversion_rate = Decimal(total_orders) / Decimal(total_clicks) * 100
            
            epc = None
            if total_clicks > 0:
                epc = total_commission / Decimal(total_clicks)
            
            # Build response
            return PostPerformanceResponse(
                post_id=post.id,
                instagram_post_id=post.instagram_post_id,
                post_type=post.post_type.value,
                post_url=post.post_url,
                caption=post.caption[:100] + '...' if post.caption and len(post.caption) > 100 else post.caption,
                published_at=post.published_at,
                ig_views=post.ig_views,
                ig_likes=post.ig_likes,
                ig_comments=post.ig_comments,
                total_clicks=total_clicks,
                total_orders=total_orders,
                total_revenue=total_revenue,
                total_commission=total_commission,
                ctr=ctr.quantize(Decimal('0.01')) if ctr else None,
                conversion_rate=conversion_rate.quantize(Decimal('0.01')) if conversion_rate else None,
                epc=epc.quantize(Decimal('0.01')) if epc else None,
                link_count=perf_data.link_count or 0,
                currency=perf_data.currency or 'USD'
            )
            
        except Exception as e:
            logger.error(f"Error getting post performance: {e}")
            return None
    
    async def get_posts_performance_by_user(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        sort_by: str = "revenue",  # revenue, clicks, orders, conversion_rate
        limit: int = 100,
        offset: int = 0
    ) -> List[PostPerformanceResponse]:
        """
        Get performance for all user's posts
        
        Args:
            user_id: User identifier
            date_from: Start date (optional)
            date_to: End date (optional)
            sort_by: Sorting criteria
            limit: Number of results
            offset: Pagination offset
            
        Returns:
            List of post performance responses
        """
        try:
            # Get user's posts
            posts_result = await self.db.execute(
                select(InstagramPost)
                .where(InstagramPost.user_id == user_id)
                .order_by(desc(InstagramPost.published_at))
                .limit(limit)
                .offset(offset)
            )
            posts = posts_result.scalars().all()
            
            # Get performance for each post
            performances = []
            for post in posts:
                perf = await self.get_post_performance(post.id, date_from, date_to)
                if perf:
                    performances.append(perf)
            
            # Sort results
            if sort_by == "revenue":
                performances.sort(key=lambda x: x.total_revenue, reverse=True)
            elif sort_by == "clicks":
                performances.sort(key=lambda x: x.total_clicks, reverse=True)
            elif sort_by == "orders":
                performances.sort(key=lambda x: x.total_orders, reverse=True)
            elif sort_by == "conversion_rate":
                performances.sort(key=lambda x: x.conversion_rate or 0, reverse=True)
            
            return performances
            
        except Exception as e:
            logger.error(f"Error getting user posts performance: {e}")
            return []
    
    async def get_summary_stats(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> PerformanceStatsResponse:
        """
        Get summary statistics for user
        
        Args:
            user_id: User identifier
            date_from: Start date (optional)
            date_to: End date (optional)
            
        Returns:
            Summary statistics
        """
        try:
            # Query link performance totals
            link_query = select(
                func.sum(LinkPerformance.clicks).label('total_clicks'),
                func.sum(LinkPerformance.orders).label('total_orders'),
                func.sum(LinkPerformance.revenue).label('total_revenue'),
                func.sum(LinkPerformance.commission).label('total_commission'),
                func.max(LinkPerformance.currency).label('currency')
            ).where(LinkPerformance.user_id == user_id)
            
            if date_from:
                link_query = link_query.where(LinkPerformance.report_date >= date_from)
            if date_to:
                link_query = link_query.where(LinkPerformance.report_date <= date_to)
            
            result = await self.db.execute(link_query)
            totals = result.first()
            
            # Calculate averages
            total_clicks = totals.total_clicks or 0
            total_orders = totals.total_orders or 0
            total_revenue = Decimal(str(totals.total_revenue or 0))
            total_commission = Decimal(str(totals.total_commission or 0))
            
            avg_conversion_rate = None
            if total_clicks > 0:
                avg_conversion_rate = Decimal(total_orders) / Decimal(total_clicks) * 100
            
            avg_epc = None
            if total_clicks > 0:
                avg_epc = total_commission / Decimal(total_clicks)
            
            # Get top links
            top_links = await self.get_links_performance_by_user(
                user_id, date_from, date_to, limit=5
            )
            # Sort by revenue
            top_links.sort(key=lambda x: x.total_revenue, reverse=True)
            
            # Get top posts
            top_posts = await self.get_posts_performance_by_user(
                user_id, date_from, date_to, sort_by="revenue", limit=5
            )
            
            return PerformanceStatsResponse(
                total_clicks=total_clicks,
                total_orders=total_orders,
                total_revenue=total_revenue,
                total_commission=total_commission,
                average_conversion_rate=avg_conversion_rate.quantize(Decimal('0.01')) if avg_conversion_rate else None,
                average_epc=avg_epc.quantize(Decimal('0.01')) if avg_epc else None,
                top_links=top_links[:5],
                top_posts=top_posts[:5],
                date_from=date_from,
                date_to=date_to,
                currency=totals.currency or 'USD'
            )
            
        except Exception as e:
            logger.error(f"Error getting summary stats: {e}")
            return PerformanceStatsResponse(currency='USD')
    
    async def calculate_and_store_post_performance(
        self,
        post_id: int,
        report_date: date
    ):
        """
        Calculate and store aggregated post performance for a specific date
        
        This should be run after link performance data is synced
        
        Args:
            post_id: Post ID
            report_date: Date to calculate for
        """
        try:
            # Get all links for this post
            links_result = await self.db.execute(
                select(MergeLink).where(MergeLink.instagram_post_id == post_id)
            )
            links = links_result.scalars().all()
            
            if not links:
                logger.info(f"No links found for post {post_id}")
                return
            
            link_ids = [link.id for link in links]
            user_id = links[0].user_id
            
            # Aggregate performance from all links
            perf_query = select(
                func.sum(LinkPerformance.clicks).label('total_clicks'),
                func.sum(LinkPerformance.orders).label('total_orders'),
                func.sum(LinkPerformance.items_ordered).label('total_items'),
                func.sum(LinkPerformance.revenue).label('total_revenue'),
                func.sum(LinkPerformance.revenue_direct).label('total_revenue_direct'),
                func.sum(LinkPerformance.revenue_indirect).label('total_revenue_indirect'),
                func.sum(LinkPerformance.commission).label('total_commission'),
                func.sum(LinkPerformance.commission_direct).label('total_commission_direct'),
                func.sum(LinkPerformance.commission_indirect).label('total_commission_indirect'),
                func.max(LinkPerformance.currency).label('currency')
            ).where(
                and_(
                    LinkPerformance.link_id.in_(link_ids),
                    LinkPerformance.report_date == report_date
                )
            )
            
            result = await self.db.execute(perf_query)
            perf_data = result.first()
            
            # Calculate metrics
            total_clicks = perf_data.total_clicks or 0
            total_orders = perf_data.total_orders or 0
            
            conversion_rate = Decimal(0)
            if total_clicks > 0:
                conversion_rate = Decimal(total_orders) / Decimal(total_clicks) * 100
            
            # Check if record exists
            existing = await self.db.execute(
                select(PostPerformance).where(
                    and_(
                        PostPerformance.post_id == post_id,
                        PostPerformance.report_date == report_date
                    )
                )
            )
            post_perf = existing.scalars().first()
            
            if post_perf:
                # Update existing
                post_perf.total_clicks = total_clicks
                post_perf.total_orders = total_orders
                post_perf.total_items_ordered = perf_data.total_items or 0
                post_perf.total_revenue = perf_data.total_revenue or 0
                post_perf.total_revenue_direct = perf_data.total_revenue_direct or 0
                post_perf.total_revenue_indirect = perf_data.total_revenue_indirect or 0
                post_perf.total_commission = perf_data.total_commission or 0
                post_perf.total_commission_direct = perf_data.total_commission_direct or 0
                post_perf.total_commission_indirect = perf_data.total_commission_indirect or 0
                post_perf.conversion_rate = conversion_rate
                post_perf.link_count = len(links)
                post_perf.currency = perf_data.currency or 'USD'
                post_perf.updated_at = datetime.utcnow()
            else:
                # Create new
                post_perf = PostPerformance(
                    post_id=post_id,
                    user_id=user_id,
                    report_date=report_date,
                    total_clicks=total_clicks,
                    total_orders=total_orders,
                    total_items_ordered=perf_data.total_items or 0,
                    total_revenue=perf_data.total_revenue or 0,
                    total_revenue_direct=perf_data.total_revenue_direct or 0,
                    total_revenue_indirect=perf_data.total_revenue_indirect or 0,
                    total_commission=perf_data.total_commission or 0,
                    total_commission_direct=perf_data.total_commission_direct or 0,
                    total_commission_indirect=perf_data.total_commission_indirect or 0,
                    conversion_rate=conversion_rate,
                    link_count=len(links),
                    currency=perf_data.currency or 'USD'
                )
                self.db.add(post_perf)
            
            await self.db.commit()
            logger.info(f"Calculated post performance for post {post_id} on {report_date}")
            
        except Exception as e:
            logger.error(f"Error calculating post performance: {e}")
            await self.db.rollback()

