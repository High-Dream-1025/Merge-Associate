"""Instagram post performance aggregation model"""

from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, Index, Date
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class PostPerformance(Base):
    """
    Aggregated performance metrics for Instagram posts
    
    Combines all link performance data for links associated with a post
    Calculated daily from link_performance table
    """
    __tablename__ = "post_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey('instagram_posts.id'), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Date for this performance record
    report_date = Column(Date, nullable=False, index=True)
    
    # Performance metrics (aggregated from all links in this post)
    total_clicks = Column(Integer, default=0, nullable=False)
    total_orders = Column(Integer, default=0, nullable=False)
    total_items_ordered = Column(Integer, default=0, nullable=False)
    
    # Revenue metrics
    total_revenue = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_revenue_direct = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_revenue_indirect = Column(Numeric(10, 2), default=0.0, nullable=False)
    
    # Commission metrics
    total_commission = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_commission_direct = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_commission_indirect = Column(Numeric(10, 2), default=0.0, nullable=False)
    
    # Calculated metrics
    conversion_rate = Column(Numeric(5, 2), default=0.0, nullable=True)  # orders / clicks * 100
    ctr = Column(Numeric(5, 2), default=0.0, nullable=True)  # clicks / views * 100 (if views available)
    epc = Column(Numeric(10, 2), default=0.0, nullable=True)  # Earnings per click
    average_order_value = Column(Numeric(10, 2), default=0.0, nullable=True)
    
    # Number of links in this post
    link_count = Column(Integer, default=0, nullable=False)
    
    # Currency
    currency = Column(String(10), nullable=False, default="USD")
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relationships
    post = relationship("InstagramPost", back_populates="performance_records")
    
    __table_args__ = (
        Index('idx_post_perf_date', 'post_id', 'report_date', unique=True),  # One record per post per day
        Index('idx_post_perf_user_date', 'user_id', 'report_date'),
        Index('idx_post_perf_revenue', 'total_revenue'),  # For finding top-performing posts
    )
    
    def __repr__(self):
        return f"<PostPerformance(post_id={self.post_id}, date={self.report_date}, revenue={self.total_revenue})>"

