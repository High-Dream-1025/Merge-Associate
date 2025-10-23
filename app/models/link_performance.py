"""Link performance tracking model"""

from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, Index, Date
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class LinkPerformance(Base):
    """
    Tracks performance metrics for individual Merge links
    
    Data is synced from Amazon Associates Reports API
    Time-series data stored per day per link
    """
    __tablename__ = "link_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    link_id = Column(Integer, ForeignKey('merge_links.id'), nullable=False, index=True)
    user_id = Column(String(255), nullable=False, index=True)
    
    # Date for this performance record
    report_date = Column(Date, nullable=False, index=True)
    
    # Performance metrics
    clicks = Column(Integer, default=0, nullable=False)
    orders = Column(Integer, default=0, nullable=False)  # Conversions
    items_ordered = Column(Integer, default=0, nullable=False)  # Total items in orders
    
    # Revenue metrics (in market currency)
    revenue = Column(Numeric(10, 2), default=0.0, nullable=False)  # Total revenue (direct + indirect)
    revenue_direct = Column(Numeric(10, 2), default=0.0, nullable=False)  # From clicked product
    revenue_indirect = Column(Numeric(10, 2), default=0.0, nullable=False)  # Other items in same session
    
    # Commission metrics (what you earn)
    commission = Column(Numeric(10, 2), default=0.0, nullable=False)
    commission_direct = Column(Numeric(10, 2), default=0.0, nullable=False)
    commission_indirect = Column(Numeric(10, 2), default=0.0, nullable=False)
    
    # Calculated metrics (can be computed from above)
    conversion_rate = Column(Numeric(5, 2), default=0.0, nullable=True)  # orders / clicks * 100
    epc = Column(Numeric(10, 2), default=0.0, nullable=True)  # Earnings per click
    average_order_value = Column(Numeric(10, 2), default=0.0, nullable=True)  # revenue / orders
    
    # Currency for this record
    currency = Column(String(10), nullable=False, default="USD")
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Data source tracking
    source = Column(String(50), nullable=True)  # 'api', 'csv_import', 'manual'
    
    # Relationships
    link = relationship("MergeLink", back_populates="performance_records")
    
    __table_args__ = (
        Index('idx_link_perf_date', 'link_id', 'report_date', unique=True),  # One record per link per day
        Index('idx_link_perf_user_date', 'user_id', 'report_date'),
        Index('idx_link_perf_report_date', 'report_date'),
    )
    
    def __repr__(self):
        return f"<LinkPerformance(link_id={self.link_id}, date={self.report_date}, revenue={self.revenue})>"

