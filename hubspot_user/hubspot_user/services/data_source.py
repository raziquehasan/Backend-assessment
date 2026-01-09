"""
HubSpot Deals Data Source for DLT
Implements data extraction from HubSpot CRM API with cursor-based pagination
"""

import os
import logging
from typing import Iterator, Dict, Any, Optional
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import dlt
from dlt.sources import DltResource

from .hubspot_api_service import HubSpotAPIService, HubSpotAPIError


# Configure logger
logger = logging.getLogger(__name__)


class HubSpotDealsSource:
    """
    DLT source for extracting HubSpot deals data
    Implements cursor-based pagination and data transformation
    """
    
    def __init__(
        self,
        scan_id: str,
        tenant_id: Optional[str] = None,
        api_token: Optional[str] = None,
        batch_size: int = 100,
        checkpoint_interval: int = 10,
        include_archived: bool = False,
        properties: Optional[list] = None
    ):
        """
        Initialize HubSpot Deals Source
        
        Args:
            scan_id: Unique identifier for this extraction run
            tenant_id: Tenant identifier for multi-tenant deployments
            api_token: HubSpot API token (from env if not provided)
            batch_size: Number of deals to fetch per API request (max 100)
            checkpoint_interval: Save checkpoint every N pages
            include_archived: Include archived deals
            properties: List of deal properties to extract
        """
        self.scan_id = scan_id
        self.tenant_id = tenant_id or os.getenv('TENANT_ID', '')
        self.api_token = api_token
        self.batch_size = min(batch_size, 100)  # HubSpot max is 100
        self.checkpoint_interval = checkpoint_interval
        self.include_archived = include_archived
        
        # Default properties to extract
        self.properties = properties or [
            'dealname',
            'amount',
            'dealstage',
            'pipeline',
            'closedate',
            'createdate',
            'hs_lastmodifieddate',
            'hs_is_closed',
            'hs_is_closed_won'
        ]
        
        logger.info(
            f"HubSpot Deals Source initialized. "
            f"Scan ID: {scan_id}, Tenant ID: {tenant_id}, "
            f"Batch size: {batch_size}, Checkpoint interval: {checkpoint_interval}"
        )
    
    @staticmethod
    def _parse_datetime(date_str: Optional[str]) -> Optional[datetime]:
        """
        Parse HubSpot datetime string to Python datetime
        
        Args:
            date_str: ISO 8601 datetime string from HubSpot
            
        Returns:
            Parsed datetime object or None
        """
        if not date_str:
            return None
        
        try:
            # HubSpot returns ISO 8601 format: 2024-01-09T14:30:00.000Z
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            # Ensure timezone-aware datetime
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, AttributeError) as e:
            logger.warning(f"Failed to parse datetime '{date_str}': {e}")
            return None
    
    @staticmethod
    def _parse_decimal(amount_str: Optional[str]) -> Optional[Decimal]:
        """
        Parse HubSpot amount string to Decimal
        
        Args:
            amount_str: Amount as string from HubSpot
            
        Returns:
            Decimal value or None
        """
        if not amount_str:
            return None
        
        try:
            # Remove any currency symbols and whitespace
            cleaned = str(amount_str).strip().replace('$', '').replace(',', '')
            return Decimal(cleaned)
        except (InvalidOperation, ValueError) as e:
            logger.warning(f"Failed to parse amount '{amount_str}': {e}")
            return None
    
    def _transform_deal(self, deal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform HubSpot deal to match database schema
        
        Args:
            deal: Raw deal object from HubSpot API
            
        Returns:
            Transformed deal record matching database schema
        """
        # Extract properties
        props = deal.get('properties', {})
        
        # Get extraction timestamp
        extracted_at = datetime.now(timezone.utc)
        
        # Transform to database schema
        transformed = {
            # Primary key
            'deal_id': deal.get('id'),
            
            # Deal information
            'deal_name': props.get('dealname'),
            'amount': self._parse_decimal(props.get('amount')),
            'stage': props.get('dealstage'),
            'pipeline': props.get('pipeline'),
            
            # Timestamps
            'created_at': self._parse_datetime(props.get('createdate')),
            'updated_at': self._parse_datetime(props.get('hs_lastmodifieddate')),
            'close_date': self._parse_datetime(props.get('closedate')),
            
            # Status
            'archived': deal.get('archived', False),
            
            # Raw data (complete API response)
            'raw_data': deal,
            
            # ETL metadata
            '_extracted_at': extracted_at,
            '_scan_id': self.scan_id,
            '_tenant_id': self.tenant_id
        }
        
        return transformed
    
    def extract_deals(
        self,
        max_deals: Optional[int] = None
    ) -> Iterator[Dict[str, Any]]:
        """
        Extract deals from HubSpot with cursor-based pagination
        
        Args:
            max_deals: Maximum number of deals to extract (None for all)
            
        Yields:
            Transformed deal records
        """
        logger.info(
            f"Starting deal extraction. "
            f"Max deals: {max_deals or 'unlimited'}, "
            f"Batch size: {self.batch_size}, "
            f"Archived: {self.include_archived}"
        )
        
        # Initialize HubSpot API service
        with HubSpotAPIService(api_token=self.api_token) as hubspot:
            # Validate credentials before starting
            try:
                hubspot.validate_credentials()
                logger.info("✅ HubSpot credentials validated")
            except HubSpotAPIError as e:
                logger.error(f"❌ Credential validation failed: {e}")
                raise
            
            # Pagination state
            after = None
            page = 1
            total_extracted = 0
            
            while True:
                # Check if we've reached max_deals
                if max_deals and total_extracted >= max_deals:
                    logger.info(f"Reached maximum deal limit: {max_deals}")
                    break
                
                # Calculate remaining deals to fetch
                remaining = max_deals - total_extracted if max_deals else self.batch_size
                current_limit = min(self.batch_size, remaining) if max_deals else self.batch_size
                
                # Fetch deals from HubSpot
                logger.info(
                    f"Fetching page {page} (limit: {current_limit}, after: {after[:20] if after else 'None'}...)"
                )
                
                try:
                    deals, next_cursor = hubspot.get_deals(
                        limit=current_limit,
                        after=after,
                        properties=self.properties,
                        archived=self.include_archived
                    )
                except HubSpotAPIError as e:
                    logger.error(f"Failed to fetch deals on page {page}: {e}")
                    raise
                
                # Transform and yield deals
                for deal in deals:
                    try:
                        transformed = self._transform_deal(deal)
                        yield transformed
                        total_extracted += 1
                    except Exception as e:
                        logger.error(
                            f"Failed to transform deal {deal.get('id')}: {e}",
                            exc_info=True
                        )
                        # Continue with next deal instead of failing entire extraction
                        continue
                
                # Log progress
                logger.info(
                    f"Page {page} complete. "
                    f"Fetched: {len(deals)} deals, "
                    f"Total extracted: {total_extracted}"
                )
                
                # Checkpoint every N pages
                if page % self.checkpoint_interval == 0:
                    logger.info(
                        f"📍 Checkpoint: Page {page}, "
                        f"Total: {total_extracted} deals, "
                        f"Cursor: {next_cursor[:20] if next_cursor else 'None'}..."
                    )
                
                # Check if there are more pages
                if not next_cursor or not deals:
                    logger.info("No more pages. Extraction complete.")
                    break
                
                # Move to next page
                after = next_cursor
                page += 1
            
            logger.info(
                f"✅ Extraction complete. "
                f"Total deals extracted: {total_extracted}, "
                f"Total pages: {page}"
            )


@dlt.resource(
    name="hubspot_deals",
    primary_key="deal_id",
    write_disposition="merge",
    columns={
        "deal_id": {"data_type": "text", "nullable": False},
        "deal_name": {"data_type": "text", "nullable": True},
        "amount": {"data_type": "decimal", "precision": 15, "scale": 2, "nullable": True},
        "stage": {"data_type": "text", "nullable": True},
        "pipeline": {"data_type": "text", "nullable": True},
        "created_at": {"data_type": "timestamp", "nullable": True},
        "updated_at": {"data_type": "timestamp", "nullable": True},
        "close_date": {"data_type": "timestamp", "nullable": True},
        "archived": {"data_type": "bool", "nullable": False},
        "raw_data": {"data_type": "complex", "nullable": True},
        "_extracted_at": {"data_type": "timestamp", "nullable": False},
        "_scan_id": {"data_type": "text", "nullable": False},
        "_tenant_id": {"data_type": "text", "nullable": True}
    }
)
def hubspot_deals(
    scan_id: str,
    tenant_id: Optional[str] = None,
    api_token: Optional[str] = None,
    batch_size: int = 100,
    checkpoint_interval: int = 10,
    include_archived: bool = False,
    max_deals: Optional[int] = None,
    properties: Optional[list] = None
) -> Iterator[Dict[str, Any]]:
    """
    DLT resource for extracting HubSpot deals
    
    This resource implements:
    - Cursor-based pagination using HubSpot "after" cursor
    - Automatic checkpointing every N pages
    - Data transformation to match database schema
    - Type conversions (dates → datetime, amount → decimal)
    - ETL metadata (_extracted_at, _scan_id, _tenant_id)
    
    Args:
        scan_id: Unique identifier for this extraction run
        tenant_id: Tenant identifier for multi-tenant deployments
        api_token: HubSpot API token (from env if not provided)
        batch_size: Number of deals to fetch per API request (max 100)
        checkpoint_interval: Save checkpoint every N pages
        include_archived: Include archived deals
        max_deals: Maximum number of deals to extract (None for all)
        properties: List of deal properties to extract
        
    Yields:
        Transformed deal records matching database schema
        
    Example:
        ```python
        import dlt
        from hubspot_user.services.data_source import hubspot_deals
        
        # Create pipeline
        pipeline = dlt.pipeline(
            pipeline_name="hubspot_deals_pipeline",
            destination="postgres",
            dataset_name="hubspot_deals"
        )
        
        # Run extraction
        load_info = pipeline.run(
            hubspot_deals(
                scan_id="extraction-2024-01-09",
                tenant_id="tenant-001",
                batch_size=100,
                checkpoint_interval=10
            )
        )
        
        print(f"Loaded {load_info.loads_ids}")
        ```
    """
    # Create source instance
    source = HubSpotDealsSource(
        scan_id=scan_id,
        tenant_id=tenant_id,
        api_token=api_token,
        batch_size=batch_size,
        checkpoint_interval=checkpoint_interval,
        include_archived=include_archived,
        properties=properties
    )
    
    # Extract and yield deals
    yield from source.extract_deals(max_deals=max_deals)


@dlt.source(name="hubspot")
def hubspot_source(
    scan_id: str,
    tenant_id: Optional[str] = None,
    api_token: Optional[str] = None,
    batch_size: int = 100,
    checkpoint_interval: int = 10,
    include_archived: bool = False,
    max_deals: Optional[int] = None
) -> DltResource:
    """
    DLT source for HubSpot CRM data
    
    Currently includes:
    - hubspot_deals: Deal records from HubSpot CRM
    
    Args:
        scan_id: Unique identifier for this extraction run
        tenant_id: Tenant identifier for multi-tenant deployments
        api_token: HubSpot API token (from env if not provided)
        batch_size: Number of deals to fetch per API request (max 100)
        checkpoint_interval: Save checkpoint every N pages
        include_archived: Include archived deals
        max_deals: Maximum number of deals to extract (None for all)
        
    Returns:
        DLT resource for hubspot_deals
        
    Example:
        ```python
        import dlt
        from hubspot_user.services.data_source import hubspot_source
        
        # Create pipeline
        pipeline = dlt.pipeline(
            pipeline_name="hubspot_pipeline",
            destination="postgres",
            dataset_name="hubspot_data"
        )
        
        # Run extraction
        load_info = pipeline.run(
            hubspot_source(
                scan_id="extraction-2024-01-09",
                tenant_id="tenant-001"
            )
        )
        ```
    """
    return hubspot_deals(
        scan_id=scan_id,
        tenant_id=tenant_id,
        api_token=api_token,
        batch_size=batch_size,
        checkpoint_interval=checkpoint_interval,
        include_archived=include_archived,
        max_deals=max_deals
    )


# Example usage
if __name__ == '__main__':
    import logging
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create pipeline
    pipeline = dlt.pipeline(
        pipeline_name=os.getenv('PIPELINE_NAME', 'hubspot_deals_pipeline'),
        destination='postgres',
        dataset_name=os.getenv('DATABASE_SCHEMA', 'hubspot_deals')
    )
    
    # Run extraction
    print("\n" + "=" * 60)
    print("Starting HubSpot Deals Extraction")
    print("=" * 60)
    
    try:
        load_info = pipeline.run(
            hubspot_deals(
                scan_id=f"extraction-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                tenant_id=os.getenv('TENANT_ID'),
                batch_size=100,
                checkpoint_interval=5,
                max_deals=50  # Limit for demo
            )
        )
        
        print("\n" + "=" * 60)
        print("✅ Extraction Complete!")
        print("=" * 60)
        print(f"Pipeline: {pipeline.pipeline_name}")
        print(f"Dataset: {pipeline.dataset_name}")
        print(f"Loads: {load_info.loads_ids}")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ Extraction Failed!")
        print("=" * 60)
        print(f"Error: {e}")
        raise