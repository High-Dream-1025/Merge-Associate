"""Instagram post/reel model"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Index, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base


class PostType(str, enum.Enum):
    """Instagram post types"""
    FEED_POST = "feed_post"
    REEL = "reel"
    STORY = "story"
    CAROUSEL = "carousel"
    IGTV = "igtv"


class InstagramPost(Base):
    """
    Stores Instagram posts/reels that contain affiliate links
    
    This data is synced from Instagram or manually added by users
    """
    __tablename__ = "instagram_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Instagram information
    instagram_post_id = Column(String(255), unique=True, nullable=False, index=True)  # IG's unique ID
    post_type = Column(Enum(PostType), nullable=False, default=PostType.FEED_POST)
    post_url = Column(String(1000), nullable=True)
    permalink = Column(String(1000), nullable=True)
    
    # Content
    caption = Column(Text, nullable=True)
    media_url = Column(String(1000), nullable=True)  # Thumbnail or image URL
    
    # Timestamps
    published_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Instagram metrics (optional - from Instagram API)
    ig_likes = Column(Integer, nullable=True)
    ig_comments = Column(Integer, nullable=True)
    ig_views = Column(Integer, nullable=True)  # For videos/reels
    ig_reach = Column(Integer, nullable=True)
    ig_engagement_rate = Column(String(20), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    merge_links = relationship("MergeLink", back_populates="instagram_post")
    performance_records = relationship("PostPerformance", back_populates="post", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_ig_user_published', 'user_id', 'published_at'),
        Index('idx_ig_post_type', 'post_type'),
    )
    
    def __repr__(self):
        return f"<InstagramPost(instagram_post_id={self.instagram_post_id}, type={self.post_type})>"

