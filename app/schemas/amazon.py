"""Amazon Associates API schemas"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from app.config import AMAZON_MARKETS


class AmazonConnectRequest(BaseModel):
    """Request to connect Amazon Associates account"""
    
    user_id: str = Field(..., description="User's unique identifier")
    market_code: str = Field(..., description="Amazon market code (US, DE, UK, etc.)")
    associate_tag: str = Field(..., description="Amazon Associates tracking ID")
    access_key_id: Optional[str] = Field(None, description="AWS Access Key for PA-API (optional)")
    secret_access_key: Optional[str] = Field(None, description="AWS Secret Key for PA-API (optional)")
    notification_email: Optional[str] = Field(None, description="Email for sync notifications")
    
    @validator('market_code')
    def validate_market_code(cls, v):
        """Validate market code is supported"""
        if v not in AMAZON_MARKETS:
            raise ValueError(f"Unsupported market code. Must be one of: {', '.join(AMAZON_MARKETS.keys())}")
        return v
    
    @validator('associate_tag')
    def validate_associate_tag(cls, v):
        """Basic validation for associate tag format"""
        if not v or len(v) < 3:
            raise ValueError("Associate tag must be at least 3 characters")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_12345",
                "market_code": "DE",
                "associate_tag": "selinaswelt-21",
                "access_key_id": "AKIAIOSFODNN7EXAMPLE",
                "secret_access_key": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
                "notification_email": "user@example.com"
            }
        }


class AmazonConnectResponse(BaseModel):
    """Response after connecting Amazon account"""
    
    success: bool
    message: str
    user_id: str
    market_code: str
    is_verified: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True


class AmazonStatusResponse(BaseModel):
    """Current status of Amazon Associates connection"""
    
    is_connected: bool
    is_active: bool
    is_verified: bool
    market_code: Optional[str] = None
    market_name: Optional[str] = None
    associate_tag: Optional[str] = None  # Masked version
    last_sync_at: Optional[datetime] = None
    last_sync_status: Optional[str] = None
    sync_enabled: bool = True
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "is_connected": True,
                "is_active": True,
                "is_verified": True,
                "market_code": "DE",
                "market_name": "Germany",
                "associate_tag": "sel***-21",
                "last_sync_at": "2025-10-23T02:00:00Z",
                "last_sync_status": "success",
                "sync_enabled": True
            }
        }


class AmazonDisconnectRequest(BaseModel):
    """Request to disconnect Amazon Associates account"""
    
    user_id: str = Field(..., description="User's unique identifier")
    confirm: bool = Field(..., description="Confirmation flag")
    
    @validator('confirm')
    def validate_confirm(cls, v):
        """Ensure user confirmed the action"""
        if not v:
            raise ValueError("Must confirm disconnection")
        return v

