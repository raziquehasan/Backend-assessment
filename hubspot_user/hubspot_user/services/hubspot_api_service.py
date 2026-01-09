"""
HubSpot API Service
Production-ready service for interacting with HubSpot CRM API v3
"""

import os
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# Configure logger
logger = logging.getLogger(__name__)


class HubSpotAPIError(Exception):
    """Base exception for HubSpot API errors"""
    pass


class HubSpotAuthenticationError(HubSpotAPIError):
    """Raised when authentication fails (401)"""
    pass


class HubSpotPermissionError(HubSpotAPIError):
    """Raised when permission is denied (403)"""
    pass


class HubSpotRateLimitError(HubSpotAPIError):
    """Raised when rate limit is exceeded (429)"""
    def __init__(self, message: str, retry_after: int = None):
        super().__init__(message)
        self.retry_after = retry_after


class HubSpotServerError(HubSpotAPIError):
    """Raised when server error occurs (500+)"""
    pass


class RateLimiter:
    """
    Rate limiter for HubSpot API
    HubSpot allows 150 requests per 10 seconds (standard tier)
    """
    
    def __init__(self, max_requests: int = 150, time_window: int = 10):
        """
        Initialize rate limiter
        
        Args:
            max_requests: Maximum number of requests allowed in time window
            time_window: Time window in seconds
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
        
    def wait_if_needed(self) -> None:
        """Wait if rate limit would be exceeded"""
        now = datetime.now()
        
        # Remove requests outside the time window
        cutoff = now - timedelta(seconds=self.time_window)
        self.requests = [req_time for req_time in self.requests if req_time > cutoff]
        
        # Check if we need to wait
        if len(self.requests) >= self.max_requests:
            # Calculate wait time
            oldest_request = min(self.requests)
            wait_time = (oldest_request + timedelta(seconds=self.time_window) - now).total_seconds()
            
            if wait_time > 0:
                logger.info(f"Rate limit approaching, waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                # Clear old requests after waiting
                self.requests = []
        
        # Record this request
        self.requests.append(now)


class HubSpotAPIService:
    """
    Production-ready HubSpot API Service
    Handles authentication, rate limiting, error handling, and pagination
    """
    
    def __init__(
        self,
        api_token: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: int = 3,
        rate_limit_max_requests: int = 150,
        rate_limit_time_window: int = 10
    ):
        """
        Initialize HubSpot API Service
        
        Args:
            api_token: HubSpot Private App Access Token (from env if not provided)
            base_url: HubSpot API base URL (from env if not provided)
            timeout: Request timeout in seconds (from env if not provided)
            max_retries: Maximum number of retry attempts
            rate_limit_max_requests: Maximum requests per time window
            rate_limit_time_window: Time window in seconds for rate limiting
        """
        # Load configuration from environment variables
        self.api_token = api_token or os.getenv('HUBSPOT_API_TOKEN')
        self.base_url = base_url or os.getenv('HUBSPOT_BASE_URL', 'https://api.hubapi.com')
        self.timeout = timeout or int(os.getenv('HUBSPOT_TIMEOUT', '30'))
        self.max_retries = max_retries
        
        # Validate required configuration
        if not self.api_token:
            raise ValueError(
                "HUBSPOT_API_TOKEN is required. "
                "Set the HUBSPOT_API_TOKEN environment variable or pass api_token parameter."
            )
        
        if not self.api_token.startswith('pat-'):
            logger.warning(
                "HubSpot API token does not start with 'pat-'. "
                "This may indicate an invalid token format."
            )
        
        # Initialize rate limiter
        self.rate_limiter = RateLimiter(
            max_requests=rate_limit_max_requests,
            time_window=rate_limit_time_window
        )
        
        # Initialize requests session with retry strategy
        self.session = self._create_session()
        
        # API endpoints
        self.deals_endpoint = '/crm/v3/objects/deals'
        self.pipelines_endpoint = '/crm/v3/pipelines/deals'
        
        logger.info(
            f"HubSpot API Service initialized. Base URL: {self.base_url}, "
            f"Timeout: {self.timeout}s, Max Retries: {self.max_retries}"
        )
    
    def _create_session(self) -> requests.Session:
        """
        Create requests session with retry strategy
        
        Returns:
            Configured requests session
        """
        session = requests.Session()
        
        # Configure retry strategy for network errors
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get request headers with authentication
        
        Returns:
            Dictionary of headers
        """
        return {
            'Authorization': f'Bearer {self.api_token}',
            'Content-Type': 'application/json',
            'User-Agent': 'HubSpot-Deals-ETL-Service/1.0'
        }
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        retry_count: int = 0
    ) -> requests.Response:
        """
        Make HTTP request to HubSpot API with error handling and retries
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            data: Request body data
            retry_count: Current retry attempt number
            
        Returns:
            Response object
            
        Raises:
            HubSpotAuthenticationError: On 401 errors
            HubSpotPermissionError: On 403 errors
            HubSpotRateLimitError: On 429 errors
            HubSpotServerError: On 500+ errors
            HubSpotAPIError: On other errors
        """
        # Apply rate limiting
        self.rate_limiter.wait_if_needed()
        
        # Build full URL
        url = f"{self.base_url}{endpoint}"
        
        # Log request
        logger.debug(
            f"API Request: {method} {url}, "
            f"Params: {params}, Retry: {retry_count}/{self.max_retries}"
        )
        
        try:
            # Make request
            response = self.session.request(
                method=method,
                url=url,
                headers=self._get_headers(),
                params=params,
                json=data,
                timeout=self.timeout
            )
            
            # Handle different status codes
            if response.status_code == 200:
                logger.debug(f"API Request successful: {method} {url}")
                return response
            
            elif response.status_code == 401:
                error_msg = "Authentication failed. Check your HubSpot API token."
                logger.error(f"401 Unauthorized: {error_msg}")
                raise HubSpotAuthenticationError(error_msg)
            
            elif response.status_code == 403:
                error_msg = (
                    "Permission denied. Ensure your HubSpot Private App has "
                    "'crm.objects.deals.read' scope enabled."
                )
                logger.error(f"403 Forbidden: {error_msg}")
                raise HubSpotPermissionError(error_msg)
            
            elif response.status_code == 429:
                # Rate limit exceeded
                retry_after = int(response.headers.get('Retry-After', 10))
                error_msg = f"Rate limit exceeded. Retry after {retry_after} seconds."
                logger.warning(f"429 Rate Limit: {error_msg}")
                
                # Retry with exponential backoff
                if retry_count < self.max_retries:
                    wait_time = min(retry_after * (2 ** retry_count), 60)
                    logger.info(f"Retrying after {wait_time} seconds (attempt {retry_count + 1}/{self.max_retries})")
                    time.sleep(wait_time)
                    return self._make_request(method, endpoint, params, data, retry_count + 1)
                else:
                    raise HubSpotRateLimitError(error_msg, retry_after)
            
            elif response.status_code >= 500:
                error_msg = f"HubSpot server error: {response.status_code}"
                logger.error(f"Server Error: {error_msg}, Response: {response.text[:200]}")
                
                # Retry on server errors
                if retry_count < self.max_retries:
                    wait_time = 2 ** retry_count
                    logger.info(f"Retrying after {wait_time} seconds (attempt {retry_count + 1}/{self.max_retries})")
                    time.sleep(wait_time)
                    return self._make_request(method, endpoint, params, data, retry_count + 1)
                else:
                    raise HubSpotServerError(error_msg)
            
            else:
                # Other errors
                error_msg = f"API request failed with status {response.status_code}: {response.text[:200]}"
                logger.error(f"API Error: {error_msg}")
                raise HubSpotAPIError(error_msg)
        
        except requests.exceptions.Timeout:
            error_msg = f"Request timeout after {self.timeout} seconds"
            logger.error(f"Timeout Error: {error_msg}")
            
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.info(f"Retrying after {wait_time} seconds (attempt {retry_count + 1}/{self.max_retries})")
                time.sleep(wait_time)
                return self._make_request(method, endpoint, params, data, retry_count + 1)
            else:
                raise HubSpotAPIError(error_msg)
        
        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {str(e)}"
            logger.error(f"Request Exception: {error_msg}")
            raise HubSpotAPIError(error_msg)
    
    def validate_credentials(self) -> bool:
        """
        Validate HubSpot API credentials by making a test request
        
        Returns:
            True if credentials are valid
            
        Raises:
            HubSpotAuthenticationError: If authentication fails
            HubSpotPermissionError: If permissions are insufficient
            HubSpotAPIError: On other errors
        """
        logger.info("Validating HubSpot API credentials...")
        
        try:
            # Make a simple request to validate credentials
            response = self._make_request(
                method='GET',
                endpoint=self.deals_endpoint,
                params={'limit': 1}
            )
            
            if response.status_code == 200:
                logger.info("✅ HubSpot API credentials validated successfully")
                return True
            
        except HubSpotAuthenticationError:
            logger.error("❌ Authentication failed - invalid API token")
            raise
        except HubSpotPermissionError:
            logger.error("❌ Permission denied - check app scopes")
            raise
        except Exception as e:
            logger.error(f"❌ Credential validation failed: {str(e)}")
            raise
    
    def get_deals(
        self,
        limit: int = 100,
        after: Optional[str] = None,
        properties: Optional[List[str]] = None,
        archived: bool = False
    ) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        """
        Get deals from HubSpot with cursor-based pagination
        
        Args:
            limit: Number of deals to fetch (max 100)
            after: Pagination cursor from previous response
            properties: List of deal properties to include
            archived: Include archived deals
            
        Returns:
            Tuple of (list of deal records, next cursor)
            
        Raises:
            HubSpotAPIError: On API errors
        """
        # Validate limit
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")
        
        # Default properties if not specified
        if properties is None:
            properties = [
                'dealname',
                'amount',
                'dealstage',
                'pipeline',
                'closedate',
                'createdate',
                'hs_lastmodifieddate'
            ]
        
        # Build query parameters
        params = {
            'limit': limit,
            'properties': ','.join(properties),
            'archived': str(archived).lower()
        }
        
        if after:
            params['after'] = after
        
        # Log pagination info
        if after:
            logger.info(f"Fetching deals: limit={limit}, after={after[:20]}..., archived={archived}")
        else:
            logger.info(f"Fetching deals: limit={limit}, archived={archived} (first page)")
        
        # Make API request
        response = self._make_request(
            method='GET',
            endpoint=self.deals_endpoint,
            params=params
        )
        
        # Parse response
        data = response.json()
        deals = data.get('results', [])
        
        # Get next cursor for pagination
        paging = data.get('paging', {})
        next_cursor = paging.get('next', {}).get('after') if paging else None
        
        # Log results
        logger.info(
            f"Retrieved {len(deals)} deals. "
            f"Next cursor: {'Yes' if next_cursor else 'No (last page)'}"
        )
        
        return deals, next_cursor
    
    def get_all_deals(
        self,
        properties: Optional[List[str]] = None,
        archived: bool = False,
        batch_size: int = 100,
        max_deals: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Get all deals from HubSpot with automatic pagination
        
        Args:
            properties: List of deal properties to include
            archived: Include archived deals
            batch_size: Number of deals per API request (max 100)
            max_deals: Maximum number of deals to fetch (None for all)
            
        Returns:
            List of all deal records
            
        Raises:
            HubSpotAPIError: On API errors
        """
        logger.info(
            f"Starting full deal extraction. "
            f"Batch size: {batch_size}, Max deals: {max_deals or 'unlimited'}, "
            f"Archived: {archived}"
        )
        
        all_deals = []
        after = None
        page = 1
        
        while True:
            # Check if we've reached max_deals
            if max_deals and len(all_deals) >= max_deals:
                logger.info(f"Reached maximum deal limit: {max_deals}")
                break
            
            # Calculate remaining deals to fetch
            remaining = max_deals - len(all_deals) if max_deals else batch_size
            current_limit = min(batch_size, remaining) if max_deals else batch_size
            
            # Fetch deals
            logger.info(f"Fetching page {page}...")
            deals, next_cursor = self.get_deals(
                limit=current_limit,
                after=after,
                properties=properties,
                archived=archived
            )
            
            # Add to results
            all_deals.extend(deals)
            
            # Log progress
            logger.info(
                f"Page {page} complete. "
                f"Fetched: {len(deals)} deals, "
                f"Total: {len(all_deals)} deals"
            )
            
            # Check if there are more pages
            if not next_cursor or not deals:
                logger.info("No more pages. Extraction complete.")
                break
            
            # Move to next page
            after = next_cursor
            page += 1
        
        logger.info(
            f"✅ Full extraction complete. "
            f"Total deals retrieved: {len(all_deals)}, "
            f"Total pages: {page}"
        )
        
        return all_deals
    
    def get_pipelines(self) -> List[Dict[str, Any]]:
        """
        Get all deal pipelines from HubSpot
        
        Returns:
            List of pipeline configurations
            
        Raises:
            HubSpotAPIError: On API errors
        """
        logger.info("Fetching deal pipelines...")
        
        response = self._make_request(
            method='GET',
            endpoint=self.pipelines_endpoint
        )
        
        data = response.json()
        pipelines = data.get('results', [])
        
        logger.info(f"Retrieved {len(pipelines)} pipeline(s)")
        
        return pipelines
    
    def close(self) -> None:
        """Close the requests session"""
        if self.session:
            self.session.close()
            logger.info("HubSpot API Service session closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
        return False


# Example usage
if __name__ == '__main__':
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize service
    try:
        with HubSpotAPIService() as hubspot:
            # Validate credentials
            hubspot.validate_credentials()
            
            # Get first 10 deals
            deals, next_cursor = hubspot.get_deals(limit=10)
            print(f"\nFetched {len(deals)} deals")
            
            # Print first deal
            if deals:
                print("\nFirst deal:")
                print(f"  ID: {deals[0].get('id')}")
                print(f"  Name: {deals[0].get('properties', {}).get('dealname')}")
                print(f"  Amount: ${deals[0].get('properties', {}).get('amount', 0)}")
            
            # Get all deals (with limit for demo)
            all_deals = hubspot.get_all_deals(max_deals=50)
            print(f"\nTotal deals fetched: {len(all_deals)}")
            
    except HubSpotAPIError as e:
        print(f"Error: {e}")
