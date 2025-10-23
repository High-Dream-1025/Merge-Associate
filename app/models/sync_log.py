"""Sync operation logging model"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, Index, Enum
from sqlalchemy.sql import func
import enum
from app.database import Base


class SyncStatus(str, enum.Enum):
    """Sync operation status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class SyncType(str, enum.Enum):
    """Type of sync operation"""
    MANUAL = "manual"
    SCHEDULED = "scheduled"
    INITIAL = "initial"  # First-time sync with historical data


class SyncLog(Base):
    """
    Logs all sync operations with Amazon Associates API
    
    Used for monitoring, debugging, and showing sync status to users
    """
    __tablename__ = "sync_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), nullable=True, index=True)  # Null for global syncs
    
    # Sync information
    sync_type = Column(Enum(SyncType), nullable=False, default=SyncType.SCHEDULED)
    status = Column(Enum(SyncStatus), nullable=False, default=SyncStatus.PENDING, index=True)
    
    # Timing
    started_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Date range synced
    date_from = Column(DateTime(timezone=True), nullable=True)
    date_to = Column(DateTime(timezone=True), nullable=True)
    
    # Results
    records_processed = Column(Integer, default=0, nullable=False)
    records_created = Column(Integer, default=0, nullable=False)
    records_updated = Column(Integer, default=0, nullable=False)
    records_failed = Column(Integer, default=0, nullable=False)
    
    # Error tracking
    error_message = Column(Text, nullable=True)
    error_details = Column(JSON, nullable=True)  # Detailed error information
    
    # Additional metadata
    sync_metadata = Column(JSON, nullable=True)  # API response info, rate limits, etc.
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_sync_user_status', 'user_id', 'status'),
        Index('idx_sync_started_at', 'started_at'),
        Index('idx_sync_type', 'sync_type'),
    )
    
    def __repr__(self):
        return f"<SyncLog(id={self.id}, user={self.user_id}, status={self.status})>"

