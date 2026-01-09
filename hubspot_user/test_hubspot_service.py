"""
Test script for HubSpot API Service
Demonstrates usage and validates configuration
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hubspot_user.services import (
    HubSpotAPIService,
    HubSpotAPIError,
    HubSpotAuthenticationError,
    HubSpotPermissionError
)

# Create logs directory if it doesn't exist
os.makedirs('logs', exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/hubspot_api_test.log')
    ]
)

logger = logging.getLogger(__name__)


def test_credentials():
    """Test 1: Validate HubSpot API credentials"""
    print("\n" + "=" * 60)
    print("TEST 1: Validating HubSpot API Credentials")
    print("=" * 60)
    
    try:
        with HubSpotAPIService() as hubspot:
            result = hubspot.validate_credentials()
            if result:
                print("✅ SUCCESS: Credentials are valid!")
                return True
    except HubSpotAuthenticationError as e:
        print(f"❌ FAILED: Authentication error - {e}")
        return False
    except HubSpotPermissionError as e:
        print(f"❌ FAILED: Permission error - {e}")
        return False
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_get_deals():
    """Test 2: Fetch deals with pagination"""
    print("\n" + "=" * 60)
    print("TEST 2: Fetching Deals (First Page)")
    print("=" * 60)
    
    try:
        with HubSpotAPIService() as hubspot:
            # Get first 10 deals
            deals, next_cursor = hubspot.get_deals(limit=10)
            
            print(f"\n✅ SUCCESS: Retrieved {len(deals)} deals")
            print(f"   Next cursor available: {'Yes' if next_cursor else 'No'}")
            
            # Display deal information
            if deals:
                print("\n📊 Deal Summary:")
                print("-" * 60)
                for i, deal in enumerate(deals[:5], 1):  # Show first 5
                    props = deal.get('properties', {})
                    print(f"\n{i}. Deal ID: {deal.get('id')}")
                    print(f"   Name: {props.get('dealname', 'N/A')}")
                    print(f"   Amount: ${props.get('amount', '0')}")
                    print(f"   Stage: {props.get('dealstage', 'N/A')}")
                    print(f"   Pipeline: {props.get('pipeline', 'N/A')}")
                
                if len(deals) > 5:
                    print(f"\n   ... and {len(deals) - 5} more deals")
            else:
                print("\n⚠️  No deals found in your HubSpot account")
                print("   Create some test deals following the documentation")
            
            return True
            
    except HubSpotAPIError as e:
        print(f"❌ FAILED: {e}")
        return False


def test_pagination():
    """Test 3: Test pagination with multiple pages"""
    print("\n" + "=" * 60)
    print("TEST 3: Testing Pagination (Max 25 deals)")
    print("=" * 60)
    
    try:
        with HubSpotAPIService() as hubspot:
            # Get up to 25 deals with pagination
            all_deals = hubspot.get_all_deals(
                batch_size=10,
                max_deals=25
            )
            
            print(f"\n✅ SUCCESS: Retrieved {len(all_deals)} total deals")
            
            # Calculate statistics
            if all_deals:
                total_amount = sum(
                    float(deal.get('properties', {}).get('amount', 0) or 0)
                    for deal in all_deals
                )
                
                print(f"\n📊 Statistics:")
                print(f"   Total Deals: {len(all_deals)}")
                print(f"   Total Value: ${total_amount:,.2f}")
                print(f"   Average Value: ${total_amount / len(all_deals):,.2f}")
                
                # Count by stage
                stages = {}
                for deal in all_deals:
                    stage = deal.get('properties', {}).get('dealstage', 'Unknown')
                    stages[stage] = stages.get(stage, 0) + 1
                
                print(f"\n   Deals by Stage:")
                for stage, count in sorted(stages.items(), key=lambda x: x[1], reverse=True):
                    print(f"     - {stage}: {count}")
            
            return True
            
    except HubSpotAPIError as e:
        print(f"❌ FAILED: {e}")
        return False


def test_pipelines():
    """Test 4: Fetch deal pipelines"""
    print("\n" + "=" * 60)
    print("TEST 4: Fetching Deal Pipelines")
    print("=" * 60)
    
    try:
        with HubSpotAPIService() as hubspot:
            pipelines = hubspot.get_pipelines()
            
            print(f"\n✅ SUCCESS: Retrieved {len(pipelines)} pipeline(s)")
            
            # Display pipeline information
            if pipelines:
                print("\n📊 Pipeline Details:")
                print("-" * 60)
                for i, pipeline in enumerate(pipelines, 1):
                    print(f"\n{i}. Pipeline ID: {pipeline.get('id')}")
                    print(f"   Label: {pipeline.get('label', 'N/A')}")
                    print(f"   Stages: {len(pipeline.get('stages', []))}")
                    
                    # Show stages
                    stages = pipeline.get('stages', [])
                    if stages:
                        print(f"   Stage Names:")
                        for stage in stages[:5]:  # Show first 5 stages
                            print(f"     - {stage.get('label', 'N/A')}")
                        if len(stages) > 5:
                            print(f"     ... and {len(stages) - 5} more stages")
            
            return True
            
    except HubSpotAPIError as e:
        print(f"❌ FAILED: {e}")
        return False


def test_error_handling():
    """Test 5: Test error handling with invalid token"""
    print("\n" + "=" * 60)
    print("TEST 5: Testing Error Handling")
    print("=" * 60)
    
    print("\nTesting with invalid token...")
    try:
        # Create service with invalid token
        hubspot = HubSpotAPIService(api_token='invalid-token-123')
        hubspot.validate_credentials()
        print("❌ FAILED: Should have raised authentication error")
        return False
    except HubSpotAuthenticationError:
        print("✅ SUCCESS: Correctly caught authentication error")
        return True
    except Exception as e:
        print(f"⚠️  Unexpected error: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("🧪 HUBSPOT API SERVICE TEST SUITE")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Check if API token is set
    if not os.getenv('HUBSPOT_API_TOKEN'):
        print("\n❌ ERROR: HUBSPOT_API_TOKEN not set in environment")
        print("   Please set your HubSpot API token in .env file")
        return
    
    # Run tests
    results = {
        'Credential Validation': test_credentials(),
        'Get Deals': test_get_deals(),
        'Pagination': test_pagination(),
        'Get Pipelines': test_pipelines(),
        'Error Handling': test_error_handling()
    }
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "-" * 60)
    print(f"Results: {passed}/{total} tests passed ({passed/total*100:.0f}%)")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 All tests passed! HubSpot API Service is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")


if __name__ == '__main__':
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Run tests
    run_all_tests()
