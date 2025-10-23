"""Amazon affiliate link utilities"""

import re
from typing import Optional, Dict
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse


class AmazonLinkProcessor:
    """Utility class for processing Amazon affiliate links"""
    
    # ASIN patterns for different Amazon domains
    ASIN_PATTERNS = [
        r'/dp/([A-Z0-9]{10})',
        r'/gp/product/([A-Z0-9]{10})',
        r'/product/([A-Z0-9]{10})',
        r'ASIN=([A-Z0-9]{10})',
        r'/ASIN/([A-Z0-9]{10})',
    ]
    
    @staticmethod
    def extract_asin(url: str) -> Optional[str]:
        """
        Extract ASIN (Amazon Standard Identification Number) from URL
        
        Args:
            url: Amazon product URL
            
        Returns:
            ASIN if found, None otherwise
        """
        for pattern in AmazonLinkProcessor.ASIN_PATTERNS:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    @staticmethod
    def clean_amazon_url(url: str, associate_tag: str) -> str:
        """
        Clean Amazon URL and add affiliate tag
        
        Process:
        1. Remove all query parameters
        2. Keep only the base product URL (up to ASIN)
        3. Add affiliate tag and ref parameter
        
        Example:
            Input: https://www.amazon.de/dp/B0D7W5CQQF?ref=ppx_yo2ov_dt_b_fed_asin_title
            Output: https://www.amazon.de/dp/B0D7W5CQQF?tag=selinaswelt-21&ref_=jcma_bst_amzeum_selinaswelt
        
        Args:
            url: Original Amazon URL
            associate_tag: Amazon Associates tracking ID
            
        Returns:
            Cleaned URL with affiliate parameters
        """
        # Parse URL
        parsed = urlparse(url)
        
        # Extract ASIN
        asin = AmazonLinkProcessor.extract_asin(url)
        if not asin:
            # If no ASIN found, return original URL with tag
            query_params = {'tag': associate_tag}
            new_query = urlencode(query_params)
            return urlunparse(parsed._replace(query=new_query))
        
        # Build clean path (up to and including ASIN)
        path = parsed.path
        if '/dp/' in path:
            # Standard format: /dp/ASIN
            clean_path = f"/dp/{asin}"
        elif '/gp/product/' in path:
            clean_path = f"/gp/product/{asin}"
        else:
            clean_path = f"/dp/{asin}"
        
        # Build affiliate query parameters
        # Format: ?tag=associate-tag&ref_=jcma_bst_amzeum_associate
        ref_param = f"jcma_bst_amzeum_{associate_tag.split('-')[0]}"
        query_params = {
            'tag': associate_tag,
            'ref_': ref_param
        }
        
        new_query = urlencode(query_params)
        
        # Reconstruct URL
        clean_url = urlunparse((
            parsed.scheme,
            parsed.netloc,
            clean_path,
            '',  # params
            new_query,
            ''   # fragment
        ))
        
        return clean_url
    
    @staticmethod
    def detect_market_from_url(url: str) -> Optional[str]:
        """
        Detect Amazon market code from URL
        
        Args:
            url: Amazon URL
            
        Returns:
            Market code (US, DE, UK, etc.) or None
        """
        domain_to_market = {
            'amazon.com': 'US',
            'amazon.de': 'DE',
            'amazon.co.uk': 'UK',
            'amazon.fr': 'FR',
            'amazon.es': 'ES',
            'amazon.it': 'IT',
            'amazon.ca': 'CA',
            'amazon.co.jp': 'JP',
        }
        
        parsed = urlparse(url)
        return domain_to_market.get(parsed.netloc)
    
    @staticmethod
    def is_valid_amazon_url(url: str) -> bool:
        """
        Check if URL is a valid Amazon product URL
        
        Args:
            url: URL to validate
            
        Returns:
            True if valid Amazon URL
        """
        if not url:
            return False
        
        parsed = urlparse(url)
        
        # Check domain
        valid_domains = [
            'amazon.com', 'amazon.de', 'amazon.co.uk',
            'amazon.fr', 'amazon.es', 'amazon.it',
            'amazon.ca', 'amazon.co.jp'
        ]
        
        if not any(domain in parsed.netloc for domain in valid_domains):
            return False
        
        # Check for ASIN
        asin = AmazonLinkProcessor.extract_asin(url)
        return asin is not None
    
    @staticmethod
    def extract_product_info(url: str) -> Dict[str, Optional[str]]:
        """
        Extract all available product information from URL
        
        Args:
            url: Amazon product URL
            
        Returns:
            Dictionary with asin, market_code, domain
        """
        return {
            'asin': AmazonLinkProcessor.extract_asin(url),
            'market_code': AmazonLinkProcessor.detect_market_from_url(url),
            'domain': urlparse(url).netloc,
            'is_valid': AmazonLinkProcessor.is_valid_amazon_url(url)
        }


# Convenience functions
def create_affiliate_link(product_url: str, associate_tag: str) -> str:
    """Create affiliate link from product URL"""
    return AmazonLinkProcessor.clean_amazon_url(product_url, associate_tag)


def get_asin(url: str) -> Optional[str]:
    """Get ASIN from Amazon URL"""
    return AmazonLinkProcessor.extract_asin(url)


def get_market(url: str) -> Optional[str]:
    """Get market code from Amazon URL"""
    return AmazonLinkProcessor.detect_market_from_url(url)

