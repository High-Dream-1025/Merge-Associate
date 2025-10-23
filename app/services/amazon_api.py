"""Amazon Associates API integration service"""

import logging
from typing import Optional, Dict, List, Tuple
from datetime import datetime, date, timedelta
import hashlib
import hmac
import base64
from urllib.parse import quote
import requests
from requests.exceptions import RequestException

from app.config import get_settings, AMAZON_MARKETS
from app.utils.encryption import decrypt_credential

logger = logging.getLogger(__name__)
settings = get_settings()


class AmazonProductAdvertisingAPI:
    """
    Amazon Product Advertising API (PA-API 5.0) Client
    
    Used for fetching product information (title, price, images)
    """
    
    def __init__(self, access_key: str, secret_key: str, associate_tag: str, market_code: str = "US"):
        self.access_key = access_key
        self.secret_key = secret_key
        self.associate_tag = associate_tag
        self.market_code = market_code
        self.market_info = AMAZON_MARKETS.get(market_code, AMAZON_MARKETS["US"])
        self.host = self.market_info["host"]
        self.region = self.market_info["region"]
        
    def get_product_info(self, asin: str) -> Optional[Dict]:
        """
        Get product information for a given ASIN
        
        Args:
            asin: Amazon Standard Identification Number
            
        Returns:
            Dictionary with product info or None if error
        """
        try:
            # Use paapi5-python-sdk if available
            from paapi5_python_sdk.api.default_api import DefaultApi
            from paapi5_python_sdk.get_items_request import GetItemsRequest
            from paapi5_python_sdk.get_items_resource import GetItemsResource
            from paapi5_python_sdk.partner_type import PartnerType
            from paapi5_python_sdk.rest import ApiException
            
            # Initialize API
            api = DefaultApi(
                access_key=self.access_key,
                secret_key=self.secret_key,
                host=self.host,
                region=self.region
            )
            
            # Create request
            get_items_request = GetItemsRequest(
                partner_tag=self.associate_tag,
                partner_type=PartnerType.ASSOCIATES,
                marketplace=f"www.{self.market_info['domain']}",
                item_ids=[asin],
                resources=[
                    GetItemsResource.ITEMINFO_TITLE,
                    GetItemsResource.OFFERS_LISTINGS_PRICE,
                    GetItemsResource.IMAGES_PRIMARY_LARGE,
                ]
            )
            
            # Call API
            response = api.get_items(get_items_request)
            
            if response.items_result and response.items_result.items:
                item = response.items_result.items[0]
                
                # Extract data
                product_info = {
                    'asin': asin,
                    'title': item.item_info.title.display_value if item.item_info and item.item_info.title else None,
                    'price': None,
                    'currency': self.market_info['currency'],
                    'image_url': None,
                    'detail_page_url': item.detail_page_url if hasattr(item, 'detail_page_url') else None
                }
                
                # Extract price
                if item.offers and item.offers.listings:
                    listing = item.offers.listings[0]
                    if listing.price:
                        product_info['price'] = f"{listing.price.amount} {listing.price.currency}"
                
                # Extract image
                if item.images and item.images.primary and item.images.primary.large:
                    product_info['image_url'] = item.images.primary.large.url
                
                return product_info
            else:
                logger.warning(f"No product found for ASIN: {asin}")
                return None
                
        except ImportError:
            logger.error("paapi5-python-sdk not installed. Install with: pip install paapi5-python-sdk")
            return None
        except ApiException as e:
            logger.error(f"PA-API error for ASIN {asin}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching product {asin}: {e}")
            return None
    
    def get_products_batch(self, asins: List[str], batch_size: int = 10) -> List[Dict]:
        """
        Get product information for multiple ASINs
        
        Args:
            asins: List of ASINs
            batch_size: Number of ASINs per API request (max 10)
            
        Returns:
            List of product info dictionaries
        """
        results = []
        
        # Process in batches
        for i in range(0, len(asins), batch_size):
            batch = asins[i:i + batch_size]
            
            for asin in batch:
                product_info = self.get_product_info(asin)
                if product_info:
                    results.append(product_info)
        
        return results


class AmazonAssociatesReportsAPI:
    """
    Amazon Associates Reports API Client
    
    Note: Amazon doesn't have a public REST API for performance reports.
    This implementation provides multiple strategies:
    1. CSV Upload - Users manually upload reports
    2. Screen Scraping - Automated browser (Selenium/Playwright)
    3. Amazon Attribution API - If available
    
    For MVP, we'll implement CSV upload strategy
    """
    
    def __init__(self, associate_tag: str, market_code: str = "US"):
        self.associate_tag = associate_tag
        self.market_code = market_code
        self.market_info = AMAZON_MARKETS.get(market_code, AMAZON_MARKETS["US"])
    
    def parse_performance_report_csv(self, csv_content: str) -> List[Dict]:
        """
        Parse Amazon Associates performance report CSV
        
        CSV format typically includes:
        - Date
        - Link ID / Tracking ID
        - Clicks
        - Orders
        - Items Ordered
        - Revenue
        - Commission
        
        Args:
            csv_content: CSV file content as string
            
        Returns:
            List of performance records
        """
        import csv
        from io import StringIO
        
        results = []
        
        try:
            csv_file = StringIO(csv_content)
            reader = csv.DictReader(csv_file)
            
            for row in reader:
                # Map CSV columns to our format
                # Note: Actual column names may vary by market and report type
                record = {
                    'date': self._parse_date(row.get('Date', '')),
                    'tracking_id': row.get('Tracking ID', row.get('Link ID', '')),
                    'clicks': int(row.get('Clicks', 0) or 0),
                    'orders': int(row.get('Orders', row.get('Ordered Items', 0)) or 0),
                    'items_ordered': int(row.get('Items Ordered', 0) or 0),
                    'revenue': float(row.get('Revenue', row.get('Earnings', 0)) or 0),
                    'commission': float(row.get('Commission', row.get('Affiliate Fees', 0)) or 0),
                    'currency': self.market_info['currency']
                }
                
                # Only include records with at least one metric
                if any([record['clicks'], record['orders'], record['revenue']]):
                    results.append(record)
            
            logger.info(f"Parsed {len(results)} records from CSV")
            return results
            
        except Exception as e:
            logger.error(f"Error parsing CSV: {e}")
            return []
    
    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parse date from various formats"""
        if not date_str:
            return None
        
        # Try common date formats
        formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%d/%m/%Y',
            '%Y/%m/%d',
            '%d.%m.%Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt).date()
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date: {date_str}")
        return None
    
    def get_report_download_url(self) -> str:
        """
        Get URL for downloading reports from Amazon Associates
        
        Returns:
            URL to Amazon Associates reports page
        """
        domain = self.market_info['domain']
        return f"https://affiliate-program.{domain}/reporting/report"


class AmazonAPIService:
    """
    High-level service for Amazon API operations
    
    Combines Product Advertising API and Reports API
    """
    
    def __init__(
        self,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        associate_tag: Optional[str] = None,
        market_code: str = "US"
    ):
        self.market_code = market_code
        self.associate_tag = associate_tag
        
        # Initialize PA-API if credentials provided
        if access_key and secret_key and associate_tag:
            self.pa_api = AmazonProductAdvertisingAPI(
                access_key=access_key,
                secret_key=secret_key,
                associate_tag=associate_tag,
                market_code=market_code
            )
        else:
            self.pa_api = None
        
        # Initialize Reports API
        if associate_tag:
            self.reports_api = AmazonAssociatesReportsAPI(
                associate_tag=associate_tag,
                market_code=market_code
            )
        else:
            self.reports_api = None
    
    @classmethod
    def from_credentials(cls, credentials_dict: Dict) -> 'AmazonAPIService':
        """
        Create service instance from decrypted credentials
        
        Args:
            credentials_dict: Dictionary with decrypted credentials
            
        Returns:
            Configured AmazonAPIService instance
        """
        return cls(
            access_key=credentials_dict.get('access_key_id'),
            secret_key=credentials_dict.get('secret_access_key'),
            associate_tag=credentials_dict.get('associate_tag'),
            market_code=credentials_dict.get('market_code', 'US')
        )
    
    def verify_credentials(self) -> Tuple[bool, str]:
        """
        Verify that API credentials are valid
        
        Returns:
            Tuple of (success, message)
        """
        if not self.pa_api:
            return False, "PA-API credentials not configured"
        
        try:
            # Try to fetch a known ASIN to test credentials
            test_asin = "B08N5WRWNW"  # Example ASIN
            result = self.pa_api.get_product_info(test_asin)
            
            if result:
                return True, "Credentials verified successfully"
            else:
                return False, "Could not fetch product data - check credentials"
                
        except Exception as e:
            logger.error(f"Credential verification failed: {e}")
            return False, f"Verification error: {str(e)}"
    
    def enrich_link_with_product_data(self, asin: str) -> Optional[Dict]:
        """
        Enrich link with product information from PA-API
        
        Args:
            asin: Product ASIN
            
        Returns:
            Product information dictionary or None
        """
        if not self.pa_api:
            logger.warning("PA-API not configured, cannot enrich product data")
            return None
        
        return self.pa_api.get_product_info(asin)
    
    def parse_performance_csv(self, csv_content: str) -> List[Dict]:
        """
        Parse performance report CSV
        
        Args:
            csv_content: CSV file content
            
        Returns:
            List of performance records
        """
        if not self.reports_api:
            logger.error("Reports API not configured")
            return []
        
        return self.reports_api.parse_performance_report_csv(csv_content)

