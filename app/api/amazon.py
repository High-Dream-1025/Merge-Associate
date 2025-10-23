"""Amazon Associates authentication API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.amazon import (
    AmazonConnectRequest,
    AmazonConnectResponse,
    AmazonStatusResponse,
    AmazonDisconnectRequest
)
from app.services.amazon_auth import AmazonAuthService

router = APIRouter(prefix="/api/v1/amazon", tags=["Amazon Associates"])


@router.post("/connect", response_model=AmazonConnectResponse, status_code=status.HTTP_201_CREATED)
async def connect_amazon_account(
    request: AmazonConnectRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Connect user's Amazon Associates account
    
    This endpoint allows users to connect their Amazon Associates account
    by providing their tracking ID and optional PA-API credentials.
    
    **Required:**
    - user_id: Unique user identifier
    - market_code: Amazon market (US, DE, UK, FR, ES, IT, CA, JP)
    - associate_tag: Amazon Associates tracking ID (e.g., "selinaswelt-21")
    
    **Optional:**
    - access_key_id: AWS Access Key for Product Advertising API
    - secret_access_key: AWS Secret Key for Product Advertising API
    - notification_email: Email for sync notifications
    
    **Security:** All credentials are encrypted before storage.
    """
    service = AmazonAuthService(db)
    success, message, credential = await service.connect_amazon_account(request)
    
    if not success or not credential:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return AmazonConnectResponse(
        success=True,
        message=message,
        user_id=credential.user_id,
        market_code=credential.market_code,
        is_verified=credential.is_verified,
        created_at=credential.created_at
    )


@router.post("/disconnect")
async def disconnect_amazon_account(
    request: AmazonDisconnectRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Disconnect user's Amazon Associates account
    
    This will disable automatic syncing but preserve historical data.
    """
    service = AmazonAuthService(db)
    success, message = await service.disconnect_amazon_account(request.user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return {"success": True, "message": message}


@router.get("/status/{user_id}", response_model=AmazonStatusResponse)
async def get_amazon_account_status(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get current status of user's Amazon Associates connection
    
    Returns information about:
    - Connection status
    - Market/region
    - Last sync time and status
    - Whether automatic sync is enabled
    """
    service = AmazonAuthService(db)
    return await service.get_account_status(user_id)


@router.post("/verify/{user_id}")
async def verify_credentials(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify that stored Amazon API credentials are valid
    
    This makes a test API call to verify credentials work.
    Only works if PA-API credentials were provided.
    """
    service = AmazonAuthService(db)
    credential = await service.get_credentials_by_user(user_id)
    
    if not credential:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No Amazon account connected"
        )
    
    success, message = await service.verify_credentials(credential.id)
    
    return {
        "success": success,
        "message": message,
        "is_verified": success
    }

