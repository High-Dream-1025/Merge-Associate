"""Data synchronization API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.sync import (
    SyncTriggerRequest,
    SyncStatusResponse,
    SyncHistoryResponse
)
from app.services.sync_service import SyncService
from app.tasks.sync_tasks import sync_user_data, import_csv_for_user

router = APIRouter(prefix="/api/v1/sync", tags=["Synchronization"])


@router.post("/manual", response_model=SyncStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_manual_sync(
    request: SyncTriggerRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Trigger manual data synchronization
    
    This endpoint initiates a background task to sync Amazon performance data.
    The sync runs asynchronously - use the returned sync_id to check status.
    
    **Note:** Amazon doesn't provide a public REST API for performance reports.
    This endpoint sets up the sync framework. For actual data, use CSV upload.
    """
    # Trigger background task
    task = sync_user_data.delay(
        user_id=request.user_id,
        date_from=request.date_from.isoformat() if request.date_from else None,
        date_to=request.date_to.isoformat() if request.date_to else None
    )
    
    # Return immediately with task info
    return {
        "sync_id": 0,  # Placeholder - actual sync_id created by task
        "user_id": request.user_id,
        "sync_type": "manual",
        "status": "in_progress",
        "started_at": None,
        "completed_at": None,
        "records_processed": 0,
        "records_created": 0,
        "records_updated": 0,
        "records_failed": 0,
        "task_id": task.id
    }


@router.post("/upload-csv/{user_id}", response_model=SyncStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_performance_csv(
    user_id: str,
    file: UploadFile = File(..., description="Amazon Associates performance report CSV"),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload Amazon Associates performance report CSV
    
    **How to get the CSV:**
    1. Go to Amazon Associates dashboard
    2. Navigate to Reports
    3. Select date range
    4. Download report as CSV
    5. Upload here
    
    The system will automatically:
    - Parse the CSV
    - Match data to your links
    - Calculate metrics
    - Update post performance
    
    **CSV Format:** Standard Amazon Associates report format with columns:
    - Date
    - Tracking ID / Link ID
    - Clicks
    - Orders
    - Revenue
    - Commission
    """
    # Read file content
    content = await file.read()
    csv_content = content.decode('utf-8')
    
    if not csv_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty CSV file"
        )
    
    # Trigger background task
    task = import_csv_for_user.delay(
        user_id=user_id,
        csv_content=csv_content
    )
    
    return {
        "sync_id": 0,
        "user_id": user_id,
        "sync_type": "manual",
        "status": "in_progress",
        "started_at": None,
        "completed_at": None,
        "records_processed": 0,
        "records_created": 0,
        "records_updated": 0,
        "records_failed": 0,
        "task_id": task.id
    }


@router.get("/status/{sync_id}", response_model=SyncStatusResponse)
async def get_sync_status(
    sync_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get status of a sync operation
    
    Use this to check the progress and results of a sync job.
    """
    service = SyncService(db)
    sync_log = await service.get_sync_status(sync_id)
    
    if not sync_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sync log not found"
        )
    
    return SyncStatusResponse(
        sync_id=sync_log.id,
        user_id=sync_log.user_id,
        sync_type=sync_log.sync_type.value,
        status=sync_log.status.value,
        started_at=sync_log.started_at,
        completed_at=sync_log.completed_at,
        duration_seconds=sync_log.duration_seconds,
        records_processed=sync_log.records_processed,
        records_created=sync_log.records_created,
        records_updated=sync_log.records_updated,
        records_failed=sync_log.records_failed,
        error_message=sync_log.error_message,
        date_from=sync_log.date_from,
        date_to=sync_log.date_to
    )


@router.get("/history/{user_id}", response_model=SyncHistoryResponse)
async def get_sync_history(
    user_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """
    Get sync history for a user
    
    Returns a list of all sync operations with their status and results.
    Useful for debugging and monitoring sync health.
    """
    service = SyncService(db)
    syncs = await service.get_user_sync_history(user_id, limit, offset)
    
    sync_responses = [
        SyncStatusResponse(
            sync_id=s.id,
            user_id=s.user_id,
            sync_type=s.sync_type.value,
            status=s.status.value,
            started_at=s.started_at,
            completed_at=s.completed_at,
            duration_seconds=s.duration_seconds,
            records_processed=s.records_processed,
            records_created=s.records_created,
            records_updated=s.records_updated,
            records_failed=s.records_failed,
            error_message=s.error_message,
            date_from=s.date_from,
            date_to=s.date_to
        )
        for s in syncs
    ]
    
    return SyncHistoryResponse(
        syncs=sync_responses,
        total=len(sync_responses),
        page=offset // limit + 1 if limit > 0 else 1,
        page_size=limit
    )

