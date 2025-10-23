"""Merge affiliate link model"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Index, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class MergeLink(Base):
    """
    Stores Merge affiliate links created by users
    
    These are the shortened/branded links that contain Amazon affiliate tags
    """
    __tablename__ = "merge_links"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Link information
    short_code = Column(String(50), unique=True, nullable=False, index=True)  # e.g., "abc123"
    merge_url = Column(String(500), nullable=False)  # Full merge.com/abc123 URL
    destination_url = Column(Text, nullable=False)  # Amazon URL with affiliate tag
    
    # Amazon product information
    amazon_asin = Column(String(20), nullable=True, index=True)  # Product ASIN
    amazon_market = Column(String(10), nullable=False, default="US")
    product_title = Column(String(500), nullable=True)
    product_image_url = Column(String(1000), nullable=True)
    product_price = Column(String(50), nullable=True)
    
    # Associated Instagram post (optional - will be linked later)
    instagram_post_id = Column(Integer, ForeignKey('instagram_posts.id'), nullable=True, index=True)
    
    # Metadata
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Optional: Custom notes or tags
    notes = Column(Text, nullable=True)
    tags = Column(String(500), nullable=True)  # Comma-separated tags
    
    # Relationships
    instagram_post = relationship("InstagramPost", back_populates="merge_links")
    performance_records = relationship("LinkPerformance", back_populates="link", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_merge_user_asin', 'user_id', 'amazon_asin'),
        Index('idx_merge_user_market', 'user_id', 'amazon_market'),
        Index('idx_merge_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<MergeLink(short_code={self.short_code}, asin={self.amazon_asin})>"

