"""Data synchronization schemas"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date


class SyncTriggerRequest(BaseModel):
    """Request to trigger manual sync"""
    
    user_id: str = Field(..., description="User ID to sync data for")
    date_from: Optional[date] = Field(None, description="Start date for sync (defaults to last sync)")
    date_to: Optional[date] = Field(None, description="End date for sync (defaults to today)")
    force: bool = Field(False, description="Force sync even if recently synced")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_12345",
                "date_from": "2025-10-01",
                "date_to": "2025-10-23",
                "force": False
            }
        }


class SyncStatusResponse(BaseModel):
    """Status of a sync operation"""
    
    sync_id: int
    user_id: Optional[str] = None
    sync_type: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    
    # Progress
    records_processed: int = 0
    records_created: int = 0
    records_updated: int = 0
    records_failed: int = 0
    
    # Error info
    error_message: Optional[str] = None
    
    # Date range
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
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
                "error_message": None,
                "date_from": "2025-10-01T00:00:00Z",
                "date_to": "2025-10-23T00:00:00Z"
            }
        }


class SyncHistoryResponse(BaseModel):
    """Historical sync operations"""
    
    syncs: list[SyncStatusResponse]
    total: int
    page: int = 1
    page_size: int = 20

