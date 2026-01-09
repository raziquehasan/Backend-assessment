"""
HubSpot Configuration Verification Script
Verifies that all required environment variables are set correctly
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def verify_hubspot_config():
    """Verify HubSpot configuration"""
    print("=" * 60)
    print("HubSpot Deals ETL Service - Configuration Verification")
    print("=" * 60)
    print()
    
    # Check required variables
    required_vars = {
        'HUBSPOT_API_TOKEN': 'HubSpot Private App Access Token',
        'HUBSPOT_BASE_URL': 'HubSpot API Base URL',
        'PIPELINE_NAME': 'DLT Pipeline Name',
        'DATABASE_SCHEMA': 'Database Schema Name',
    }
    
    optional_vars = {
        'TENANT_ID': 'Tenant ID (for multi-tenant)',
        'DB_HOST': 'Database Host',
        'DB_PORT': 'Database Port',
        'DB_NAME': 'Database Name',
        'DB_USER': 'Database Username',
        'DB_PASSWORD': 'Database Password',
    }
    
    all_ok = True
    
    print("✓ Required Configuration:")
    print("-" * 60)
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if 'TOKEN' in var or 'PASSWORD' in var or 'SECRET' in var:
                display_value = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
            else:
                display_value = value
            print(f"  ✅ {var}: {display_value}")
        else:
            print(f"  ❌ {var}: NOT SET")
            all_ok = False
    
    print()
    print("ℹ Optional Configuration:")
    print("-" * 60)
    for var, description in optional_vars.items():
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if 'PASSWORD' in var or 'SECRET' in var:
                display_value = "***"
            else:
                display_value = value
            print(f"  ✅ {var}: {display_value}")
        else:
            print(f"  ⚠️  {var}: Not set (using default)")
    
    print()
    print("=" * 60)
    
    # Validate HubSpot token format
    token = os.getenv('HUBSPOT_API_TOKEN')
    if token:
        if token.startswith('pat-'):
            print("✅ HubSpot token format is valid (starts with 'pat-')")
        else:
            print("⚠️  HubSpot token format may be invalid (should start with 'pat-')")
            all_ok = False
    
    # Test API connectivity (optional)
    print()
    print("Testing HubSpot API connectivity...")
    print("-" * 60)
    
    try:
        import requests
        
        base_url = os.getenv('HUBSPOT_BASE_URL', 'https://api.hubapi.com')
        token = os.getenv('HUBSPOT_API_TOKEN')
        
        if token:
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(
                f'{base_url}/crm/v3/objects/deals?limit=1',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Successfully connected to HubSpot API")
                data = response.json()
                total_deals = len(data.get('results', []))
                print(f"✅ Found {total_deals} deal(s) in your HubSpot account")
            elif response.status_code == 401:
                print("❌ Authentication failed - check your access token")
                all_ok = False
            elif response.status_code == 403:
                print("❌ Permission denied - check your app has 'crm.objects.deals.read' scope")
                all_ok = False
            else:
                print(f"⚠️  API returned status code: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
        else:
            print("⚠️  Skipping API test - HUBSPOT_API_TOKEN not set")
    
    except ImportError:
        print("⚠️  'requests' library not installed - skipping API test")
        print("   Install with: pip install requests")
    except Exception as e:
        print(f"⚠️  API test failed: {str(e)}")
    
    print()
    print("=" * 60)
    
    if all_ok:
        print("✅ Configuration is valid! You're ready to run the ETL service.")
    else:
        print("❌ Configuration has issues. Please fix the errors above.")
    
    print("=" * 60)
    
    return all_ok


if __name__ == '__main__':
    verify_hubspot_config()
