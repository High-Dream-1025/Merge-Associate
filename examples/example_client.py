"""Example Python client for Merge Amazon Associates API"""

import requests
from typing import Optional, Dict, Any
from datetime import date, datetime


class MergeAmazonClient:
    """
    Python client for Merge Amazon Associates Integration API
    
    Example usage:
        client = MergeAmazonClient("http://localhost:8000")
        
        # Connect account
        client.connect_amazon_account(
            user_id="user_123",
            market_code="DE",
            associate_tag="yourname-21"
        )
        
        # Upload CSV
        client.upload_csv("user_123", "report.csv")
        
        # Get performance
        posts = client.get_posts_performance("user_123")
        for post in posts:
            print(f"{post['post_url']}: ${post['total_revenue']}")
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()
        return response.json()
    
    # Amazon Account Management
    
    def connect_amazon_account(
        self,
        user_id: str,
        market_code: str,
        associate_tag: str,
        access_key_id: Optional[str] = None,
        secret_access_key: Optional[str] = None,
        notification_email: Optional[str] = None
    ) -> Dict:
        """Connect Amazon Associates account"""
        data = {
            "user_id": user_id,
            "market_code": market_code,
            "associate_tag": associate_tag,
            "access_key_id": access_key_id,
            "secret_access_key": secret_access_key,
            "notification_email": notification_email
        }
        return self._request("POST", "/api/v1/amazon/connect", json=data)
    
    def get_account_status(self, user_id: str) -> Dict:
        """Get Amazon account connection status"""
        return self._request("GET", f"/api/v1/amazon/status/{user_id}")
    
    def disconnect_account(self, user_id: str) -> Dict:
        """Disconnect Amazon account"""
        data = {"user_id": user_id, "confirm": True}
        return self._request("POST", "/api/v1/amazon/disconnect", json=data)
    
    # Performance Data
    
    def get_link_performance(
        self,
        link_id: int,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Dict:
        """Get performance for a specific link"""
        params = {}
        if date_from:
            params['date_from'] = date_from.isoformat()
        if date_to:
            params['date_to'] = date_to.isoformat()
        
        return self._request("GET", f"/api/v1/performance/links/{link_id}", params=params)
    
    def get_links_performance(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        limit: int = 100,
        offset: int = 0
    ) -> list:
        """Get performance for all user's links"""
        params = {
            "user_id": user_id,
            "limit": limit,
            "offset": offset
        }
        if date_from:
            params['date_from'] = date_from.isoformat()
        if date_to:
            params['date_to'] = date_to.isoformat()
        
        return self._request("GET", "/api/v1/performance/links", params=params)
    
    def get_post_performance(
        self,
        post_id: int,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Dict:
        """Get performance for a specific Instagram post"""
        params = {}
        if date_from:
            params['date_from'] = date_from.isoformat()
        if date_to:
            params['date_to'] = date_to.isoformat()
        
        return self._request("GET", f"/api/v1/performance/posts/{post_id}", params=params)
    
    def get_posts_performance(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        sort_by: str = "revenue",
        limit: int = 100,
        offset: int = 0
    ) -> list:
        """Get performance for all user's posts"""
        params = {
            "user_id": user_id,
            "sort_by": sort_by,
            "limit": limit,
            "offset": offset
        }
        if date_from:
            params['date_from'] = date_from.isoformat()
        if date_to:
            params['date_to'] = date_to.isoformat()
        
        return self._request("GET", "/api/v1/performance/posts", params=params)
    
    def get_stats(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None
    ) -> Dict:
        """Get summary statistics"""
        params = {}
        if date_from:
            params['date_from'] = date_from.isoformat()
        if date_to:
            params['date_to'] = date_to.isoformat()
        
        return self._request("GET", f"/api/v1/performance/stats/{user_id}", params=params)
    
    # Data Sync
    
    def trigger_sync(
        self,
        user_id: str,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        force: bool = False
    ) -> Dict:
        """Trigger manual data synchronization"""
        data = {
            "user_id": user_id,
            "date_from": date_from.isoformat() if date_from else None,
            "date_to": date_to.isoformat() if date_to else None,
            "force": force
        }
        return self._request("POST", "/api/v1/sync/manual", json=data)
    
    def upload_csv(self, user_id: str, csv_file_path: str) -> Dict:
        """Upload Amazon Associates performance report CSV"""
        with open(csv_file_path, 'rb') as f:
            files = {'file': f}
            url = f"{self.base_url}/api/v1/sync/upload-csv/{user_id}"
            response = self.session.post(url, files=files)
            response.raise_for_status()
            return response.json()
    
    def get_sync_status(self, sync_id: int) -> Dict:
        """Get status of a sync operation"""
        return self._request("GET", f"/api/v1/sync/status/{sync_id}")
    
    def get_sync_history(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0
    ) -> Dict:
        """Get sync history for user"""
        params = {"limit": limit, "offset": offset}
        return self._request("GET", f"/api/v1/sync/history/{user_id}", params=params)
    
    # Link Management
    
    def match_link_to_post(self, link_id: int, post_id: int) -> Dict:
        """Manually match a link to a post"""
        return self._request("POST", f"/api/v1/links/match/{link_id}/post/{post_id}")
    
    def unmatch_link(self, link_id: int) -> Dict:
        """Remove link-to-post association"""
        return self._request("DELETE", f"/api/v1/links/match/{link_id}")
    
    def auto_match_links(
        self,
        user_id: str,
        time_window_hours: int = 24
    ) -> Dict:
        """Automatically match all unmatched links"""
        params = {"time_window_hours": time_window_hours}
        return self._request("POST", f"/api/v1/links/auto-match/{user_id}", params=params)
    
    def get_unmatched_links(self, user_id: str, limit: int = 100) -> Dict:
        """Get all unmatched links"""
        params = {"limit": limit}
        return self._request("GET", f"/api/v1/links/unmatched/{user_id}", params=params)
    
    def get_post_suggestions(self, link_id: int, limit: int = 5) -> Dict:
        """Get suggested posts for a link"""
        params = {"limit": limit}
        return self._request("GET", f"/api/v1/links/suggestions/{link_id}", params=params)


# Example usage
if __name__ == "__main__":
    # Initialize client
    client = MergeAmazonClient("http://localhost:8000")
    
    # Example 1: Connect Amazon account
    print("1. Connecting Amazon account...")
    try:
        result = client.connect_amazon_account(
            user_id="demo_user",
            market_code="DE",
            associate_tag="demo-21",
            notification_email="demo@example.com"
        )
        print(f"   ✓ Connected: {result['message']}")
    except requests.HTTPError as e:
        print(f"   ✗ Error: {e}")
    
    # Example 2: Check account status
    print("\n2. Checking account status...")
    try:
        status = client.get_account_status("demo_user")
        print(f"   Connected: {status['is_connected']}")
        print(f"   Market: {status.get('market_name', 'N/A')}")
        print(f"   Last sync: {status.get('last_sync_at', 'Never')}")
    except requests.HTTPError as e:
        print(f"   ✗ Error: {e}")
    
    # Example 3: Upload CSV (if file exists)
    print("\n3. Uploading CSV report...")
    try:
        # result = client.upload_csv("demo_user", "amazon_report.csv")
        # print(f"   ✓ Upload initiated: Sync ID {result['sync_id']}")
        print("   (Skipped - no CSV file)")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Example 4: Get summary stats
    print("\n4. Getting performance stats...")
    try:
        stats = client.get_stats("demo_user")
        print(f"   Total Clicks: {stats['total_clicks']}")
        print(f"   Total Orders: {stats['total_orders']}")
        print(f"   Total Revenue: ${stats['total_revenue']}")
        print(f"   Total Commission: ${stats['total_commission']}")
    except requests.HTTPError as e:
        print(f"   ✗ Error: {e}")
    
    # Example 5: Get top posts
    print("\n5. Getting top performing posts...")
    try:
        posts = client.get_posts_performance(
            user_id="demo_user",
            sort_by="revenue",
            limit=5
        )
        for i, post in enumerate(posts, 1):
            print(f"   {i}. {post.get('post_url', 'N/A')}")
            print(f"      Revenue: ${post['total_revenue']}, Orders: {post['total_orders']}")
    except requests.HTTPError as e:
        print(f"   ✗ Error: {e}")
    
    print("\nDone!")

