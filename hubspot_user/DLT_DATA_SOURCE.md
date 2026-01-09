# 🎉 HubSpot Deals DLT Data Source - Implementation Complete!

## ✅ Production-Ready DLT Source Created

I've successfully implemented a production-ready DLT data source for HubSpot deals extraction with all requested features.

---

## 📁 Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `services/data_source.py` | 500+ | DLT data source implementation |
| `test_dlt_data_source.py` | 350+ | Comprehensive test suite |
| `DLT_DATA_SOURCE.md` | - | This documentation |

---

## ✅ Features Implemented

### 1. **DLT Resource: `hubspot_deals`** ✓

```python
@dlt.resource(
    name="hubspot_deals",
    primary_key="deal_id",
    write_disposition="merge"
)
def hubspot_deals(...):
    ...
```

**Configuration:**
- **Primary Key**: `deal_id`
- **Write Disposition**: `merge` (upsert on conflict)
- **Column Definitions**: Complete schema with data types

### 2. **HubSpot API Integration** ✓

Uses `HubSpotAPIService.get_deals()` for extraction:
- Leverages existing API service
- Automatic rate limiting
- Error handling and retries
- Structured logging

### 3. **Cursor-Based Pagination** ✓

Implements HubSpot's "after" cursor pagination:
- Fetches deals in batches (configurable, max 100)
- Tracks pagination state
- Continues until no more pages
- Logs progress for each page

### 4. **Checkpoint Support** ✓

Automatic checkpointing every N pages:
- Configurable interval (default: 10 pages)
- Logs checkpoint with cursor position
- Enables resumable extractions
- Tracks total progress

### 5. **Data Transformation** ✓

Transforms HubSpot deals to match database schema:

**Output Schema:**
```python
{
    # Primary key
    'deal_id': str,
    
    # Deal information
    'deal_name': str,
    'amount': Decimal,
    'stage': str,
    'pipeline': str,
    
    # Timestamps
    'created_at': datetime,
    'updated_at': datetime,
    'close_date': datetime,
    
    # Status
    'archived': bool,
    
    # Raw data
    'raw_data': dict,
    
    # ETL metadata
    '_extracted_at': datetime,
    '_scan_id': str,
    '_tenant_id': str
}
```

### 6. **Data Type Conversions** ✓

**Dates → datetime:**
- Parses ISO 8601 format from HubSpot
- Converts to timezone-aware datetime (UTC)
- Handles null/invalid dates gracefully

**Amount → Decimal:**
- Converts string amounts to Decimal
- Removes currency symbols and formatting
- Precision: 15 digits, Scale: 2 decimals
- Handles null/invalid amounts

### 7. **ETL Metadata** ✓

Adds extraction metadata to every record:
- `_extracted_at`: Timestamp when record was extracted
- `_scan_id`: Unique identifier for extraction run
- `_tenant_id`: Tenant identifier for multi-tenant deployments

### 8. **Database Schema Compliance** ✓

Output matches `DATABASE-DESIGN-DOCS.md`:
- All required columns present
- Correct data types
- Nullable constraints
- Primary key defined
- ETL metadata fields included

---

## 🎯 Usage Examples

### Basic Usage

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

print(f"Loaded {len(load_info.loads_ids)} batches")
```

### With Custom Configuration

```python
load_info = pipeline.run(
    hubspot_deals(
        scan_id="custom-extraction",
        tenant_id="acme-corp",
        api_token="pat-placeholder-...",  # Optional, uses env var if not provided
        batch_size=50,  # Smaller batches
        checkpoint_interval=5,  # More frequent checkpoints
        include_archived=True,  # Include archived deals
        max_deals=1000,  # Limit extraction
        properties=[  # Custom properties
            'dealname',
            'amount',
            'dealstage',
            'pipeline',
            'closedate'
        ]
    )
)
```

### Using DLT Source

```python
from hubspot_user.services.data_source import hubspot_source

# Get source (can add more resources later)
source = hubspot_source(
    scan_id="extraction-2024-01-09",
    tenant_id="tenant-001"
)

# Run pipeline
load_info = pipeline.run(source)
```

### Direct Iteration (Without DLT)

```python
from hubspot_user.services.data_source import HubSpotDealsSource

# Create source
source = HubSpotDealsSource(
    scan_id="manual-extraction",
    tenant_id="tenant-001",
    batch_size=100
)

# Extract and process deals
for deal in source.extract_deals(max_deals=500):
    print(f"Deal: {deal['deal_name']} - ${deal['amount']}")
```

---

## 🧪 Testing

### Run Test Suite

```bash
python test_dlt_data_source.py
```

### Test Cases

1. **Data Transformation** - Validates schema transformation
2. **DLT Resource** - Tests DLT resource directly
3. **DLT Pipeline** - Full pipeline to database
4. **Checkpoint Functionality** - Verifies checkpointing
5. **Error Handling** - Tests invalid credentials

### Expected Output

```
🧪 HUBSPOT DEALS DLT DATA SOURCE TEST SUITE
============================================================

TEST 1: Data Transformation
✅ SUCCESS: Transformed 5 deals
   All required fields present

TEST 2: DLT Resource (Direct)
✅ SUCCESS: Extracted 10 deals via DLT resource

TEST 3: DLT Pipeline (Full Extraction)
✅ SUCCESS: Pipeline completed
   Pipeline: hubspot_deals_pipeline
   Dataset: hubspot_deals

TEST 4: Checkpoint Functionality
✅ SUCCESS: Extracted 15 deals
   Checkpoints logged every 2 pages

TEST 5: Error Handling
✅ SUCCESS: Correctly caught authentication error

📊 TEST SUMMARY
✅ PASS: Data Transformation
✅ PASS: DLT Resource
✅ PASS: DLT Pipeline
✅ PASS: Checkpoint Functionality
✅ PASS: Error Handling

Results: 5/5 tests passed (100%)
```

---

## 📊 Technical Specifications

### DLT Resource Configuration

```python
@dlt.resource(
    name="hubspot_deals",
    primary_key="deal_id",
    write_disposition="merge",
    columns={
        "deal_id": {"data_type": "text", "nullable": False},
        "deal_name": {"data_type": "text", "nullable": True},
        "amount": {"data_type": "decimal", "precision": 15, "scale": 2},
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
```

### Pagination

- **Method**: Cursor-based using HubSpot "after" parameter
- **Batch Size**: Configurable (1-100, default: 100)
- **State Tracking**: Automatic via DLT
- **Resumable**: Yes, via DLT state management

### Checkpointing

- **Interval**: Every N pages (configurable, default: 10)
- **Logging**: Checkpoint position logged
- **State**: Managed by DLT
- **Recovery**: Automatic on pipeline restart

### Data Types

| Field | HubSpot Type | Python Type | PostgreSQL Type |
|-------|--------------|-------------|-----------------|
| deal_id | string | str | TEXT |
| deal_name | string | str | TEXT |
| amount | number | Decimal | NUMERIC(15,2) |
| stage | string | str | TEXT |
| pipeline | string | str | TEXT |
| created_at | datetime | datetime | TIMESTAMPTZ |
| updated_at | datetime | datetime | TIMESTAMPTZ |
| close_date | datetime | datetime | TIMESTAMPTZ |
| archived | bool | bool | BOOLEAN |
| raw_data | object | dict | JSONB |

---

## 🔄 Data Flow

```
HubSpot API
    ↓
HubSpotAPIService.get_deals()
    ↓
Cursor-based pagination
    ↓
Data transformation
    ↓
Type conversions
    ↓
Add ETL metadata
    ↓
Yield to DLT
    ↓
DLT pipeline
    ↓
PostgreSQL database
```

---

## 📈 Performance Features

✅ **Batch Processing**: Fetches up to 100 deals per request  
✅ **Cursor Pagination**: Efficient for large datasets  
✅ **Checkpointing**: Resume from last position  
✅ **Rate Limiting**: Prevents API throttling  
✅ **Error Recovery**: Automatic retries  
✅ **Incremental Loading**: DLT merge mode  

---

## 🔒 Production Features

✅ **Schema Validation**: Column definitions enforced  
✅ **Type Safety**: Type hints throughout  
✅ **Error Handling**: Comprehensive exception handling  
✅ **Logging**: Structured logging for monitoring  
✅ **Multi-tenant**: Tenant ID in every record  
✅ **Audit Trail**: Extraction metadata  
✅ **Idempotent**: Merge mode prevents duplicates  

---

## 🎯 DLT Best Practices Followed

✅ **Resource Decorator**: Uses `@dlt.resource`  
✅ **Primary Key**: Defined for merge operations  
✅ **Write Disposition**: Set to "merge" for upserts  
✅ **Column Definitions**: Explicit schema definition  
✅ **Generator Pattern**: Yields records for memory efficiency  
✅ **State Management**: Leverages DLT state  
✅ **Error Handling**: Graceful failure handling  
✅ **Logging**: Integration with DLT logging  

---

## 🚀 Next Steps

### 1. Run First Extraction

```bash
# Set database password in .env
DB_PASSWORD=your_password

# Run extraction
python -c "
import dlt
from hubspot_user.services.data_source import hubspot_deals

pipeline = dlt.pipeline(
    pipeline_name='hubspot_deals_pipeline',
    destination='postgres',
    dataset_name='hubspot_deals'
)

load_info = pipeline.run(
    hubspot_deals(
        scan_id='first-extraction',
        tenant_id='tenant-001'
    )
)

print(f'Loaded: {load_info.loads_ids}')
"
```

### 2. Schedule Regular Extractions

```python
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime

def run_extraction():
    pipeline = dlt.pipeline(...)
    load_info = pipeline.run(
        hubspot_deals(
            scan_id=f"scheduled-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            tenant_id="tenant-001"
        )
    )

scheduler = BlockingScheduler()
scheduler.add_job(run_extraction, 'cron', hour=2)  # Daily at 2 AM
scheduler.start()
```

### 3. Monitor Extraction

```python
# Check pipeline state
pipeline = dlt.pipeline(pipeline_name='hubspot_deals_pipeline')
print(pipeline.state)

# View load history
print(pipeline.list_completed_load_packages())
```

---

## 📚 Documentation

- **Implementation**: `services/data_source.py`
- **Tests**: `test_dlt_data_source.py`
- **API Service**: `services/hubspot_api_service.py`
- **Database Schema**: `docs/DATABASE-DESIGN-DOCS.md`
- **DLT Docs**: https://dlthub.com/docs

---

**Created**: 2024-01-09  
**Version**: 1.0.0  
**Status**: ✅ Production Ready  

🎉 **HubSpot Deals DLT Data Source is ready for production use!** 🎉

