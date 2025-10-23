"""Amazon Associates authentication service"""

import logging
from typing import Optional, Tuple, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models.amazon_credentials import AmazonCredential
from app.schemas.amazon import AmazonConnectRequest, AmazonStatusResponse
from app.utils.encryption import encrypt_credential, decrypt_credential, mask_credential
from app.services.amazon_api import AmazonAPIService
from app.config import AMAZON_MARKETS

logger = logging.getLogger(__name__)


class AmazonAuthService:
    """Service for managing Amazon Associates authentication"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def connect_amazon_account(
        self,
        request: AmazonConnectRequest
    ) -> Tuple[bool, str, Optional[AmazonCredential]]:
        """
        Connect user's Amazon Associates account
        
        Args:
            request: Connection request with credentials
            
        Returns:
            Tuple of (success, message, credential_object)
        """
        try:
            # Check if user already has credentials
            existing = await self.get_credentials_by_user(request.user_id)
            
            # Encrypt sensitive data
            encrypted_tag = encrypt_credential(request.associate_tag)
            encrypted_access_key = encrypt_credential(request.access_key_id) if request.access_key_id else None
            encrypted_secret_key = encrypt_credential(request.secret_access_key) if request.secret_access_key else None
            
            if existing:
                # Update existing credentials
                existing.market_code = request.market_code
                existing.associate_tag = encrypted_tag
                existing.access_key_id = encrypted_access_key
                existing.secret_access_key = encrypted_secret_key
                existing.notification_email = request.notification_email
                existing.is_active = True
                existing.is_verified = False  # Will verify separately
                existing.updated_at = datetime.utcnow()
                
                credential = existing
                message = "Amazon Associates account updated successfully"
            else:
                # Create new credentials
                credential = AmazonCredential(
                    user_id=request.user_id,
                    market_code=request.market_code,
                    associate_tag=encrypted_tag,
                    access_key_id=encrypted_access_key,
                    secret_access_key=encrypted_secret_key,
                    notification_email=request.notification_email,
                    is_active=True,
                    is_verified=False,
                    sync_enabled=True
                )
                
                self.db.add(credential)
                message = "Amazon Associates account connected successfully"
            
            await self.db.commit()
            await self.db.refresh(credential)
            
            # Verify credentials if PA-API keys provided
            if request.access_key_id and request.secret_access_key:
                await self.verify_credentials(credential.id)
            
            logger.info(f"Connected Amazon account for user {request.user_id}")
            return True, message, credential
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error connecting Amazon account: {e}")
            return False, f"Failed to connect account: {str(e)}", None
    
    async def disconnect_amazon_account(self, user_id: str) -> Tuple[bool, str]:
        """
        Disconnect user's Amazon Associates account
        
        Args:
            user_id: User identifier
            
        Returns:
            Tuple of (success, message)
        """
        try:
            credential = await self.get_credentials_by_user(user_id)
            
            if not credential:
                return False, "No Amazon account connected"
            
            # Soft delete - just mark as inactive
            credential.is_active = False
            credential.sync_enabled = False
            credential.updated_at = datetime.utcnow()
            
            await self.db.commit()
            
            logger.info(f"Disconnected Amazon account for user {user_id}")
            return True, "Amazon Associates account disconnected"
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error disconnecting Amazon account: {e}")
            return False, f"Failed to disconnect account: {str(e)}"
    
    async def get_credentials_by_user(self, user_id: str) -> Optional[AmazonCredential]:
        """Get user's Amazon credentials"""
        result = await self.db.execute(
            select(AmazonCredential).where(
                AmazonCredential.user_id == user_id,
                AmazonCredential.is_active == True
            )
        )
        return result.scalars().first()
    
    async def get_credentials_by_id(self, credential_id: int) -> Optional[AmazonCredential]:
        """Get credentials by ID"""
        result = await self.db.execute(
            select(AmazonCredential).where(AmazonCredential.id == credential_id)
        )
        return result.scalars().first()
    
    def decrypt_credentials(self, credential: AmazonCredential) -> Dict[str, str]:
        """
        Decrypt user credentials for API use
        
        Args:
            credential: Database credential object
            
        Returns:
            Dictionary with decrypted credentials
        """
        return {
            'associate_tag': decrypt_credential(credential.associate_tag),
            'access_key_id': decrypt_credential(credential.access_key_id) if credential.access_key_id else None,
            'secret_access_key': decrypt_credential(credential.secret_access_key) if credential.secret_access_key else None,
            'market_code': credential.market_code
        }
    
    async def verify_credentials(self, credential_id: int) -> Tuple[bool, str]:
        """
        Verify that stored credentials are valid
        
        Args:
            credential_id: Credential record ID
            
        Returns:
            Tuple of (success, message)
        """
        try:
            credential = await self.get_credentials_by_id(credential_id)
            
            if not credential:
                return False, "Credentials not found"
            
            # Decrypt credentials
            decrypted = self.decrypt_credentials(credential)
            
            # Create API service and verify
            api_service = AmazonAPIService.from_credentials(decrypted)
            success, message = api_service.verify_credentials()
            
            # Update verification status
            credential.is_verified = success
            credential.updated_at = datetime.utcnow()
            await self.db.commit()
            
            return success, message
            
        except Exception as e:
            logger.error(f"Error verifying credentials: {e}")
            return False, f"Verification failed: {str(e)}"
    
    async def get_account_status(self, user_id: str) -> AmazonStatusResponse:
        """
        Get current status of user's Amazon Associates connection
        
        Args:
            user_id: User identifier
            
        Returns:
            Status response object
        """
        credential = await self.get_credentials_by_user(user_id)
        
        if not credential:
            return AmazonStatusResponse(
                is_connected=False,
                is_active=False,
                is_verified=False,
                sync_enabled=False
            )
        
        # Decrypt and mask associate tag for display
        associate_tag = decrypt_credential(credential.associate_tag)
        masked_tag = mask_credential(associate_tag)
        
        # Get market name
        market_info = AMAZON_MARKETS.get(credential.market_code, {})
        market_name = market_info.get('name', credential.market_code)
        
        return AmazonStatusResponse(
            is_connected=True,
            is_active=credential.is_active,
            is_verified=credential.is_verified,
            market_code=credential.market_code,
            market_name=market_name,
            associate_tag=masked_tag,
            last_sync_at=credential.last_sync_at,
            last_sync_status=credential.last_sync_status,
            sync_enabled=credential.sync_enabled
        )
    
    async def update_sync_status(
        self,
        user_id: str,
        status: str,
        sync_time: Optional[datetime] = None
    ):
        """
        Update last sync status and time
        
        Args:
            user_id: User identifier
            status: Sync status (success, failed, in_progress)
            sync_time: Time of sync (defaults to now)
        """
        credential = await self.get_credentials_by_user(user_id)
        
        if credential:
            credential.last_sync_status = status
            credential.last_sync_at = sync_time or datetime.utcnow()
            await self.db.commit()
    
    async def get_all_active_credentials(self) -> list[AmazonCredential]:
        """
        Get all active credentials for scheduled sync
        
        Returns:
            List of active credentials
        """
        result = await self.db.execute(
            select(AmazonCredential).where(
                AmazonCredential.is_active == True,
                AmazonCredential.sync_enabled == True
            )
        )
        return result.scalars().all()

