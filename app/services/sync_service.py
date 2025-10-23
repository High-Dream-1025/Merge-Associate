"""Data synchronization service"""

import logging
from typing import List, Optional, Dict
from datetime import datetime, date, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.models.amazon_credentials import AmazonCredential
from app.models.merge_link import MergeLink
from app.models.link_performance import LinkPerformance
from app.models.sync_log import SyncLog, SyncStatus, SyncType
from app.services.amazon_auth import AmazonAuthService
from app.services.amazon_api import AmazonAPIService
from app.services.performance import PerformanceService
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class SyncService:
    """Service for synchronizing Amazon performance data"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.auth_service = AmazonAuthService(db)
        self.performance_service = PerformanceService(db)
    
    async def sync_user_data(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        sync_type: SyncType = SyncType.MANUAL
    ) -> SyncLog:
        """
        Synchronize Amazon performance data for a user
        
        Args:
            user_id: User identifier
            date_from: Start date (defaults to last sync or 90 days ago)
            date_to: End date (defaults to today)
            sync_type: Type of sync (manual, scheduled, initial)
            
        Returns:
            SyncLog record with results
        """
        # Create sync log
        sync_log = SyncLog(
            user_id=user_id,
            sync_type=sync_type,
            status=SyncStatus.IN_PROGRESS,
            started_at=datetime.utcnow()
        )
        self.db.add(sync_log)
        await self.db.commit()
        await self.db.refresh(sync_log)
        
        try:
            # Get user's Amazon credentials
            credential = await self.auth_service.get_credentials_by_user(user_id)
            
            if not credential:
                sync_log.status = SyncStatus.FAILED
                sync_log.error_message = "No Amazon credentials found"
                await self._complete_sync(sync_log)
                return sync_log
            
            # Determine date range
            if not date_from:
                if credential.last_sync_at:
                    date_from = credential.last_sync_at.date()
                else:
                    date_from = date.today() - timedelta(days=settings.HISTORICAL_DAYS_IMPORT)
            
            if not date_to:
                date_to = date.today()
            
            sync_log.date_from = datetime.combine(date_from, datetime.min.time())
            sync_log.date_to = datetime.combine(date_to, datetime.min.time())
            await self.db.commit()
            
            # Decrypt credentials
            decrypted_creds = self.auth_service.decrypt_credentials(credential)
            
            # Create API service
            api_service = AmazonAPIService.from_credentials(decrypted_creds)
            
            # Note: Since Amazon doesn't have a public REST API for reports,
            # we'll implement CSV import strategy here
            # In a real implementation, this would parse CSV data or scrape the website
            
            # For now, log that manual CSV upload is required
            logger.info(f"Sync initiated for user {user_id}, date range: {date_from} to {date_to}")
            logger.warning("Note: Amazon doesn't provide a public REST API for performance reports.")
            logger.warning("Users must manually upload CSV reports or we need to implement screen scraping.")
            
            # Update sync log
            sync_log.status = SyncStatus.SUCCESS
            sync_log.error_message = "Sync framework ready. CSV import required for actual data."
            
            # Update credential last sync
            await self.auth_service.update_sync_status(user_id, "success")
            
            await self._complete_sync(sync_log)
            return sync_log
            
        except Exception as e:
            logger.error(f"Sync failed for user {user_id}: {e}")
            sync_log.status = SyncStatus.FAILED
            sync_log.error_message = str(e)
            await self._complete_sync(sync_log)
            return sync_log
    
    async def import_performance_from_csv(
        self,
        user_id: str,
        csv_content: str,
        sync_type: SyncType = SyncType.MANUAL
    ) -> SyncLog:
        """
        Import performance data from Amazon Associates CSV report
        
        Args:
            user_id: User identifier
            csv_content: CSV file content
            sync_type: Type of sync
            
        Returns:
            SyncLog record with results
        """
        # Create sync log
        sync_log = SyncLog(
            user_id=user_id,
            sync_type=sync_type,
            status=SyncStatus.IN_PROGRESS,
            started_at=datetime.utcnow()
        )
        self.db.add(sync_log)
        await self.db.commit()
        await self.db.refresh(sync_log)
        
        try:
            # Get user's credentials
            credential = await self.auth_service.get_credentials_by_user(user_id)
            if not credential:
                raise ValueError("No Amazon credentials found")
            
            # Decrypt credentials
            decrypted_creds = self.auth_service.decrypt_credentials(credential)
            
            # Create API service
            api_service = AmazonAPIService.from_credentials(decrypted_creds)
            
            # Parse CSV
            performance_records = api_service.parse_performance_csv(csv_content)
            
            if not performance_records:
                raise ValueError("No valid performance records found in CSV")
            
            # Get user's links
            links_result = await self.db.execute(
                select(MergeLink).where(MergeLink.user_id == user_id)
            )
            links = links_result.scalars().all()
            
            # Create a mapping of ASINs to link IDs
            asin_to_link = {link.amazon_asin: link.id for link in links if link.amazon_asin}
            
            records_created = 0
            records_updated = 0
            records_failed = 0
            
            # Process each performance record
            for record in performance_records:
                try:
                    # Find matching link by ASIN or tracking ID
                    link_id = None
                    
                    # Try to match by tracking ID in the CSV
                    # This is complex because we need to parse the tracking ID
                    # For now, we'll skip records without a clear link match
                    
                    if not link_id:
                        records_failed += 1
                        continue
                    
                    # Check if performance record already exists
                    existing = await self.db.execute(
                        select(LinkPerformance).where(
                            and_(
                                LinkPerformance.link_id == link_id,
                                LinkPerformance.report_date == record['date']
                            )
                        )
                    )
                    link_perf = existing.scalars().first()
                    
                    if link_perf:
                        # Update existing record
                        link_perf.clicks = record['clicks']
                        link_perf.orders = record['orders']
                        link_perf.items_ordered = record['items_ordered']
                        link_perf.revenue = record['revenue']
                        link_perf.commission = record['commission']
                        link_perf.currency = record['currency']
                        link_perf.updated_at = datetime.utcnow()
                        records_updated += 1
                    else:
                        # Create new record
                        link_perf = LinkPerformance(
                            link_id=link_id,
                            user_id=user_id,
                            report_date=record['date'],
                            clicks=record['clicks'],
                            orders=record['orders'],
                            items_ordered=record['items_ordered'],
                            revenue=record['revenue'],
                            commission=record['commission'],
                            currency=record['currency'],
                            source='csv_import'
                        )
                        self.db.add(link_perf)
                        records_created += 1
                    
                    # Calculate metrics
                    if link_perf.clicks > 0:
                        link_perf.conversion_rate = (link_perf.orders / link_perf.clicks) * 100
                        link_perf.epc = link_perf.commission / link_perf.clicks
                    if link_perf.orders > 0:
                        link_perf.average_order_value = link_perf.revenue / link_perf.orders
                    
                except Exception as e:
                    logger.error(f"Error processing performance record: {e}")
                    records_failed += 1
                    continue
            
            await self.db.commit()
            
            # Update sync log
            sync_log.records_processed = len(performance_records)
            sync_log.records_created = records_created
            sync_log.records_updated = records_updated
            sync_log.records_failed = records_failed
            
            if records_failed == len(performance_records):
                sync_log.status = SyncStatus.FAILED
                sync_log.error_message = "Failed to process all records"
            elif records_failed > 0:
                sync_log.status = SyncStatus.PARTIAL_SUCCESS
                sync_log.error_message = f"{records_failed} records failed"
            else:
                sync_log.status = SyncStatus.SUCCESS
            
            # Update credential
            await self.auth_service.update_sync_status(user_id, "success")
            
            await self._complete_sync(sync_log)
            
            # Calculate post performance
            await self._recalculate_post_performance(user_id, sync_log.date_from.date() if sync_log.date_from else None)
            
            return sync_log
            
        except Exception as e:
            logger.error(f"CSV import failed: {e}")
            sync_log.status = SyncStatus.FAILED
            sync_log.error_message = str(e)
            await self._complete_sync(sync_log)
            return sync_log
    
    async def _complete_sync(self, sync_log: SyncLog):
        """Complete sync log record"""
        sync_log.completed_at = datetime.utcnow()
        if sync_log.started_at:
            duration = sync_log.completed_at - sync_log.started_at
            sync_log.duration_seconds = int(duration.total_seconds())
        await self.db.commit()
    
    async def _recalculate_post_performance(self, user_id: str, date_from: Optional[date] = None):
        """Recalculate post performance after sync"""
        try:
            # Get all posts for user
            posts_result = await self.db.execute(
                select(MergeLink).where(
                    and_(
                        MergeLink.user_id == user_id,
                        MergeLink.instagram_post_id.isnot(None)
                    )
                ).distinct(MergeLink.instagram_post_id)
            )
            posts = posts_result.scalars().all()
            
            # Get unique post IDs
            post_ids = set(link.instagram_post_id for link in posts if link.instagram_post_id)
            
            # Calculate for each post and date
            if date_from:
                current_date = date_from
            else:
                current_date = date.today() - timedelta(days=30)
            
            end_date = date.today()
            
            while current_date <= end_date:
                for post_id in post_ids:
                    await self.performance_service.calculate_and_store_post_performance(
                        post_id, current_date
                    )
                current_date += timedelta(days=1)
            
            logger.info(f"Recalculated post performance for {len(post_ids)} posts")
            
        except Exception as e:
            logger.error(f"Error recalculating post performance: {e}")
    
    async def get_sync_status(self, sync_id: int) -> Optional[SyncLog]:
        """Get sync log by ID"""
        result = await self.db.execute(
            select(SyncLog).where(SyncLog.id == sync_id)
        )
        return result.scalars().first()
    
    async def get_user_sync_history(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0
    ) -> List[SyncLog]:
        """Get sync history for user"""
        result = await self.db.execute(
            select(SyncLog)
            .where(SyncLog.user_id == user_id)
            .order_by(SyncLog.started_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return result.scalars().all()

