"""Amazon Associates credentials model"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Index
from sqlalchemy.sql import func
from app.database import Base


class AmazonCredential(Base):
    """
    Stores encrypted Amazon Associates credentials per user
    
    Security: All sensitive fields are encrypted before storage
    """
    __tablename__ = "amazon_credentials"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), nullable=False, unique=True, index=True)
    
    # Market/Region
    market_code = Column(String(10), nullable=False, default="US")  # US, DE, UK, etc.
    
    # Encrypted credentials
    associate_tag = Column(Text, nullable=False)  # Encrypted tracking ID
    access_key_id = Column(Text, nullable=True)  # Encrypted AWS access key (for PA-API)
    secret_access_key = Column(Text, nullable=True)  # Encrypted AWS secret
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    last_sync_status = Column(String(50), nullable=True)  # success, failed, in_progress
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Additional settings (JSON-like storage)
    sync_enabled = Column(Boolean, default=True, nullable=False)
    notification_email = Column(String(255), nullable=True)
    
    __table_args__ = (
        Index('idx_amazon_user_market', 'user_id', 'market_code'),
        Index('idx_amazon_active_sync', 'is_active', 'sync_enabled'),
    )
    
    def __repr__(self):
        return f"<AmazonCredential(user_id={self.user_id}, market={self.market_code})>"

