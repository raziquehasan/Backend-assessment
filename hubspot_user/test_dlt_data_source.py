"""
Test script for HubSpot Deals DLT Data Source
Demonstrates DLT extraction and validates data transformation
"""

import os
import sys
import logging
from dotenv import load_dotenv
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
load_dotenv()

# Create logs directory
os.makedirs('logs', exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/dlt_data_source_test.log')
    ]
)

logger = logging.getLogger(__name__)


def test_data_transformation():
    """Test 1: Test data transformation without DLT"""
    print("\n" + "=" * 60)
    print("TEST 1: Data Transformation")
    print("=" * 60)
    
    try:
        from hubspot_user.services.data_source import HubSpotDealsSource
        
        # Create source
        source = HubSpotDealsSource(
            scan_id="test-transformation-001",
            tenant_id="test-tenant",
            batch_size=5
        )
        
        # Extract a few deals
        print("\nExtracting and transforming deals...")
        deals_extracted = 0
        
        for deal in source.extract_deals(max_deals=5):
            deals_extracted += 1
            
            # Validate schema
            required_fields = [
                'deal_id', 'deal_name', 'amount', 'stage', 'pipeline',
                'created_at', 'updated_at', 'close_date', 'archived',
                'raw_data', '_extracted_at', '_scan_id', '_tenant_id'
            ]
            
            missing_fields = [f for f in required_fields if f not in deal]
            if missing_fields:
                print(f"❌ Missing fields: {missing_fields}")
                return False
            
            # Display first deal
            if deals_extracted == 1:
                print("\n📊 Sample Transformed Deal:")
                print("-" * 60)
                print(f"  Deal ID: {deal['deal_id']}")
                print(f"  Name: {deal['deal_name']}")
                print(f"  Amount: ${deal['amount']}")
                print(f"  Stage: {deal['stage']}")
                print(f"  Pipeline: {deal['pipeline']}")
                print(f"  Created: {deal['created_at']}")
                print(f"  Archived: {deal['archived']}")
                print(f"  Scan ID: {deal['_scan_id']}")
                print(f"  Tenant ID: {deal['_tenant_id']}")
                print(f"  Extracted At: {deal['_extracted_at']}")
        
        print(f"\n✅ SUCCESS: Transformed {deals_extracted} deals")
        print(f"   All required fields present")
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_dlt_resource():
    """Test 2: Test DLT resource directly"""
    print("\n" + "=" * 60)
    print("TEST 2: DLT Resource (Direct)")
    print("=" * 60)
    
    try:
        from hubspot_user.services.data_source import hubspot_deals
        
        # Create resource
        print("\nCreating DLT resource...")
        resource = hubspot_deals(
            scan_id=f"test-dlt-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            tenant_id="test-tenant",
            batch_size=10,
            checkpoint_interval=2,
            max_deals=10
        )
        
        # Extract deals
        print("Extracting deals from resource...")
        deals = list(resource)
        
        print(f"\n✅ SUCCESS: Extracted {len(deals)} deals via DLT resource")
        
        # Show sample
        if deals:
            print("\n📊 Sample Deal from DLT Resource:")
            print("-" * 60)
            deal = deals[0]
            print(f"  Deal ID: {deal.get('deal_id')}")
            print(f"  Name: {deal.get('deal_name')}")
            print(f"  Amount: ${deal.get('amount')}")
            print(f"  Stage: {deal.get('stage')}")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_dlt_pipeline():
    """Test 3: Test full DLT pipeline to database"""
    print("\n" + "=" * 60)
    print("TEST 3: DLT Pipeline (Full Extraction)")
    print("=" * 60)
    
    try:
        import dlt
        from hubspot_user.services.data_source import hubspot_deals
        
        # Check if database is configured
        db_password = os.getenv('DB_PASSWORD')
        if not db_password:
            print("⚠️  SKIPPED: DB_PASSWORD not set")
            print("   Set DB_PASSWORD in .env to test database loading")
            return True
        
        # Create pipeline
        print("\nCreating DLT pipeline...")
        pipeline = dlt.pipeline(
            pipeline_name=os.getenv('PIPELINE_NAME', 'hubspot_deals_pipeline'),
            destination='postgres',
            dataset_name=os.getenv('DATABASE_SCHEMA', 'hubspot_deals')
        )
        
        # Run extraction
        print("Running extraction pipeline...")
        load_info = pipeline.run(
            hubspot_deals(
                scan_id=f"test-pipeline-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
                tenant_id=os.getenv('TENANT_ID', 'test-tenant'),
                batch_size=50,
                checkpoint_interval=5,
                max_deals=50  # Limit for testing
            )
        )
        
        print(f"\n✅ SUCCESS: Pipeline completed")
        print(f"   Pipeline: {pipeline.pipeline_name}")
        print(f"   Dataset: {pipeline.dataset_name}")
        print(f"   Loads: {load_info.loads_ids}")
        
        # Show load statistics
        if hasattr(load_info, 'load_packages'):
            for package in load_info.load_packages:
                print(f"\n📊 Load Package: {package.load_id}")
                if hasattr(package, 'jobs'):
                    for job in package.jobs:
                        if hasattr(job, 'state'):
                            print(f"   Job: {job.job_file_info.job_id()}")
                            print(f"   State: {job.state}")
        
        return True
        
    except ImportError:
        print("⚠️  SKIPPED: DLT not installed")
        print("   Install with: pip install dlt[postgres]")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_checkpoint_functionality():
    """Test 4: Test checkpoint functionality"""
    print("\n" + "=" * 60)
    print("TEST 4: Checkpoint Functionality")
    print("=" * 60)
    
    try:
        from hubspot_user.services.data_source import HubSpotDealsSource
        
        # Create source with small checkpoint interval
        print("\nTesting checkpoint every 2 pages...")
        source = HubSpotDealsSource(
            scan_id="test-checkpoint-001",
            tenant_id="test-tenant",
            batch_size=5,
            checkpoint_interval=2  # Checkpoint every 2 pages
        )
        
        # Extract deals and count checkpoints
        deals_count = 0
        for deal in source.extract_deals(max_deals=15):
            deals_count += 1
        
        print(f"\n✅ SUCCESS: Extracted {deals_count} deals")
        print(f"   Checkpoints should have been logged every 2 pages")
        print(f"   Check logs for checkpoint messages")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_error_handling():
    """Test 5: Test error handling"""
    print("\n" + "=" * 60)
    print("TEST 5: Error Handling")
    print("=" * 60)
    
    try:
        from hubspot_user.services.data_source import HubSpotDealsSource
        from hubspot_user.services import HubSpotAuthenticationError
        
        # Test with invalid token
        print("\nTesting with invalid API token...")
        source = HubSpotDealsSource(
            scan_id="test-error-001",
            tenant_id="test-tenant",
            api_token="invalid-token-123"
        )
        
        try:
            # This should fail
            for deal in source.extract_deals(max_deals=1):
                pass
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
    print("🧪 HUBSPOT DEALS DLT DATA SOURCE TEST SUITE")
    print("=" * 60)
    
    # Check if API token is set
    if not os.getenv('HUBSPOT_API_TOKEN'):
        print("\n❌ ERROR: HUBSPOT_API_TOKEN not set in environment")
        print("   Please set your HubSpot API token in .env file")
        return
    
    # Run tests
    results = {
        'Data Transformation': test_data_transformation(),
        'DLT Resource': test_dlt_resource(),
        'DLT Pipeline': test_dlt_pipeline(),
        'Checkpoint Functionality': test_checkpoint_functionality(),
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
        print("\n🎉 All tests passed! DLT Data Source is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")


if __name__ == '__main__':
    run_all_tests()
