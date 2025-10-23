"""Celery tasks for data synchronization"""

import logging
from datetime import datetime, date, timedelta
from typing import List

from app.tasks.celery_app import celery_app
from app.database import SessionLocal
from app.services.amazon_auth import AmazonAuthService
from app.services.sync_service import SyncService
from app.models.sync_log import SyncType
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


@celery_app.task(name="app.tasks.sync_tasks.sync_user_data")
def sync_user_data(user_id: str, date_from: str = None, date_to: str = None):
    """
    Sync Amazon performance data for a specific user
    
    Args:
        user_id: User identifier
        date_from: Start date (ISO format)
        date_to: End date (ISO format)
    """
    import asyncio
    
    try:
        logger.info(f"Starting sync for user {user_id}")
        
        db = SessionLocal()
        try:
            sync_service = SyncService(db)
            
            # Parse dates
            date_from_obj = date.fromisoformat(date_from) if date_from else None
            date_to_obj = date.fromisoformat(date_to) if date_to else None
            
            # Perform sync
            sync_log = sync_service.sync_user_data(
                user_id=user_id,
                date_from=date_from_obj,
                date_to=date_to_obj,
                sync_type=SyncType.MANUAL
            )
            
            logger.info(f"Sync completed for user {user_id}: {sync_log.status}")
            return {
                "sync_id": sync_log.id,
                "status": sync_log.status.value,
                "records_processed": sync_log.records_processed
            }
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error in sync task for user {user_id}: {e}")
        raise


@celery_app.task(name="app.tasks.sync_tasks.scheduled_sync_all_users")
def scheduled_sync_all_users():
    """
    Scheduled task to sync all active users
    
    Runs daily via Celery Beat
    """
    import asyncio
    
    try:
        logger.info("Starting scheduled sync for all users")
        
        db = SessionLocal()
        try:
            auth_service = AmazonAuthService(db)
            sync_service = SyncService(db)
            
            # Get all active credentials
            credentials = auth_service.get_all_active_credentials()
            
            logger.info(f"Found {len(credentials)} users to sync")
            
            results = {
                "total_users": len(credentials),
                "successful": 0,
                "failed": 0,
                "syncs": []
            }
            
            for credential in credentials:
                try:
                    logger.info(f"Syncing user {credential.user_id}")
                    
                    # Sync last 7 days to catch any late updates
                    date_from = date.today() - timedelta(days=7)
                    date_to = date.today()
                    
                    sync_log = sync_service.sync_user_data(
                        user_id=credential.user_id,
                        date_from=date_from,
                        date_to=date_to,
                        sync_type=SyncType.SCHEDULED
                    )
                    
                    if sync_log.status.value in ['success', 'partial_success']:
                        results["successful"] += 1
                    else:
                        results["failed"] += 1
                    
                    results["syncs"].append({
                        "user_id": credential.user_id,
                        "sync_id": sync_log.id,
                        "status": sync_log.status.value
                    })
                    
                except Exception as e:
                    logger.error(f"Error syncing user {credential.user_id}: {e}")
                    results["failed"] += 1
            
            logger.info(f"Scheduled sync completed: {results['successful']} successful, {results['failed']} failed")
            return results
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error in scheduled sync task: {e}")
        raise


@celery_app.task(name="app.tasks.sync_tasks.import_csv_for_user")
def import_csv_for_user(user_id: str, csv_content: str):
    """
    Import performance data from CSV for a user
    
    Args:
        user_id: User identifier
        csv_content: CSV file content as string
    """
    import asyncio
    
    try:
        logger.info(f"Starting CSV import for user {user_id}")
        
        db = SessionLocal()
        try:
            sync_service = SyncService(db)
            
            sync_log = sync_service.import_performance_from_csv(
                user_id=user_id,
                csv_content=csv_content,
                sync_type=SyncType.MANUAL
            )
            
            logger.info(f"CSV import completed for user {user_id}: {sync_log.status}")
            return {
                "sync_id": sync_log.id,
                "status": sync_log.status.value,
                "records_created": sync_log.records_created,
                "records_updated": sync_log.records_updated,
                "records_failed": sync_log.records_failed
            }
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error in CSV import task for user {user_id}: {e}")
        raise


@celery_app.task(name="app.tasks.sync_tasks.enrich_links_with_product_data")
def enrich_links_with_product_data(user_id: str):
    """
    Enrich links with product information from Amazon PA-API
    
    Args:
        user_id: User identifier
    """
    from sqlalchemy import select
    from app.models.merge_link import MergeLink
    from app.services.amazon_api import AmazonAPIService
    from app.services.amazon_auth import AmazonAuthService
    
    try:
        logger.info(f"Starting product enrichment for user {user_id}")
        
        db = SessionLocal()
        try:
            auth_service = AmazonAuthService(db)
            
            # Get user credentials
            credential = auth_service.get_credentials_by_user(user_id)
            if not credential:
                return {"error": "No credentials found"}
            
            # Get links without product info
            links_result = db.execute(
                select(MergeLink).where(
                    MergeLink.user_id == user_id,
                    MergeLink.amazon_asin.isnot(None),
                    MergeLink.product_title.is_(None)
                ).limit(50)  # Process in batches
            )
            links = links_result.scalars().all()
            
            if not links:
                return {"message": "No links to enrich"}
            
            # Decrypt credentials and create API service
            decrypted_creds = auth_service.decrypt_credentials(credential)
            api_service = AmazonAPIService.from_credentials(decrypted_creds)
            
            enriched = 0
            failed = 0
            
            for link in links:
                try:
                    product_info = api_service.enrich_link_with_product_data(link.amazon_asin)
                    
                    if product_info:
                        link.product_title = product_info.get('title')
                        link.product_image_url = product_info.get('image_url')
                        link.product_price = product_info.get('price')
                        enriched += 1
                    else:
                        failed += 1
                        
                except Exception as e:
                    logger.error(f"Error enriching link {link.id}: {e}")
                    failed += 1
            
            db.commit()
            
            logger.info(f"Product enrichment completed: {enriched} enriched, {failed} failed")
            return {
                "enriched": enriched,
                "failed": failed,
                "total": len(links)
            }
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error in product enrichment task: {e}")
        raise

