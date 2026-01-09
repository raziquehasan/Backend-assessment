"""
Services Package
Contains service classes for external API integrations and data sources
"""

from .hubspot_api_service import (
    HubSpotAPIService,
    HubSpotAPIError,
    HubSpotAuthenticationError,
    HubSpotPermissionError,
    HubSpotRateLimitError,
    HubSpotServerError,
    RateLimiter
)

from .data_source import (
    HubSpotDealsSource,
    hubspot_deals,
    hubspot_source
)

__all__ = [
    # API Service
    'HubSpotAPIService',
    'HubSpotAPIError',
    'HubSpotAuthenticationError',
    'HubSpotPermissionError',
    'HubSpotRateLimitError',
    'HubSpotServerError',
    'RateLimiter',
    # Data Source
    'HubSpotDealsSource',
    'hubspot_deals',
    'hubspot_source'
]