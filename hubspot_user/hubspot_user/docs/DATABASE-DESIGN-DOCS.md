# Database Design Documentation

## Overview

This document describes the database schema for the HubSpot Deals ETL Service. The service uses PostgreSQL as the destination database and implements a multi-tenant architecture with proper indexing and data retention strategies.

---

## Database Configuration

### Connection Details

- **Database Type**: PostgreSQL 12+
- **Default Database**: `hubspot_deals_db`
- **Default Schema**: `hubspot_deals`
- **Connection Pool Size**: 5
- **Timezone**: UTC

### Environment Variables

```env
DB_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hubspot_deals_db
DB_USER=postgres
DB_PASSWORD=<your_password>
DB_SCHEMA=hubspot_deals
DB_POOL_SIZE=5
```

---

## Schema Design

### Primary Table: `hubspot_deals`

Stores extracted deal records from HubSpot CRM with ETL metadata.

#### Table Structure

```sql
CREATE TABLE IF NOT EXISTS hubspot_deals (
    -- Primary Key
    deal_id TEXT PRIMARY KEY NOT NULL,
    
    -- Deal Information
    deal_name TEXT,
    amount NUMERIC(15, 2),
    stage TEXT,
    pipeline TEXT,
    
    -- Timestamps
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    close_date TIMESTAMPTZ,
    
    -- Status
    archived BOOLEAN NOT NULL DEFAULT FALSE,
    
    -- Raw Data
    raw_data JSONB,
    
    -- ETL Metadata
    _extracted_at TIMESTAMPTZ NOT NULL,
    _scan_id TEXT NOT NULL,
    _tenant_id TEXT,
    
    -- Indexes
    CONSTRAINT hubspot_deals_pkey PRIMARY KEY (deal_id)
);
```

#### Column Definitions

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `deal_id` | TEXT | NO | HubSpot deal ID (primary key) |
| `deal_name` | TEXT | YES | Name/title of the deal |
| `amount` | NUMERIC(15,2) | YES | Deal value in currency |
| `stage` | TEXT | YES | Current deal stage |
| `pipeline` | TEXT | YES | Pipeline identifier |
| `created_at` | TIMESTAMPTZ | YES | Deal creation timestamp |
| `updated_at` | TIMESTAMPTZ | YES | Last modification timestamp |
| `close_date` | TIMESTAMPTZ | YES | Expected/actual close date |
| `archived` | BOOLEAN | NO | Whether deal is archived |
| `raw_data` | JSONB | YES | Complete API response |
| `_extracted_at` | TIMESTAMPTZ | NO | ETL extraction timestamp |
| `_scan_id` | TEXT | NO | Extraction run identifier |
| `_tenant_id` | TEXT | YES | Tenant/organization ID |

#### Indexes

```sql
-- Primary key index (automatic)
CREATE UNIQUE INDEX IF NOT EXISTS hubspot_deals_pkey 
ON hubspot_deals (deal_id);

-- Tenant filtering
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_tenant 
ON hubspot_deals (_tenant_id);

-- Scan tracking
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_scan 
ON hubspot_deals (_scan_id);

-- Deal stage filtering
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_stage 
ON hubspot_deals (stage);

-- Pipeline filtering
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_pipeline 
ON hubspot_deals (pipeline);

-- Date range queries
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_created 
ON hubspot_deals (created_at);

CREATE INDEX IF NOT EXISTS idx_hubspot_deals_updated 
ON hubspot_deals (updated_at);

-- Extraction tracking
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_extracted 
ON hubspot_deals (_extracted_at);

-- Composite index for tenant + extraction queries
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_tenant_extracted 
ON hubspot_deals (_tenant_id, _extracted_at);

-- JSONB index for raw_data queries
CREATE INDEX IF NOT EXISTS idx_hubspot_deals_raw_data 
ON hubspot_deals USING GIN (raw_data);
```

---

## Multi-Tenant Strategy

### Tenant Isolation

The database implements **logical multi-tenancy** using the `_tenant_id` column:

- Each record includes a `_tenant_id` field
- Queries filter by `_tenant_id` for data isolation
- Indexes optimize tenant-specific queries
- Single database, multiple tenants

### Tenant ID Format

```
_tenant_id: <organization_id>
Example: "maulana-azad-college", "tenant-001", "acme-corp"
```

### Query Pattern

```sql
-- Always filter by tenant
SELECT * FROM hubspot_deals 
WHERE _tenant_id = 'tenant-001';

-- Tenant-specific aggregations
SELECT 
    stage,
    COUNT(*) as deal_count,
    SUM(amount) as total_value
FROM hubspot_deals
WHERE _tenant_id = 'tenant-001'
GROUP BY stage;
```

---

## Data Types

### Numeric Precision

**Amount Field:**
- Type: `NUMERIC(15, 2)`
- Precision: 15 total digits
- Scale: 2 decimal places
- Range: -999,999,999,999.99 to 999,999,999,999.99
- Example: `50000.00` for $50,000

### Timestamp Handling

**All timestamps use TIMESTAMPTZ:**
- Timezone-aware
- Stored in UTC
- Automatically converted to client timezone
- ISO 8601 format in API responses

**Example:**
```sql
-- Insert with timezone
INSERT INTO hubspot_deals (created_at) 
VALUES ('2024-01-09T14:30:00+00:00');

-- Query returns in UTC
SELECT created_at FROM hubspot_deals;
-- Result: 2024-01-09 14:30:00+00
```

### JSONB for Raw Data

**raw_data column:**
- Stores complete HubSpot API response
- Allows querying nested fields
- Supports indexing with GIN
- Preserves all original data

**Example:**
```sql
-- Query nested JSONB field
SELECT 
    deal_id,
    raw_data->'properties'->>'hs_is_closed_won' as is_won
FROM hubspot_deals
WHERE raw_data->'properties'->>'hs_is_closed_won' = 'true';
```

---

## ETL Metadata Fields

### Purpose

ETL metadata fields track extraction provenance and enable:
- Audit trails
- Incremental updates
- Data lineage
- Troubleshooting
- Multi-tenant isolation

### Field Descriptions

**`_extracted_at`**
- When the record was extracted
- Used for incremental loads
- Helps identify stale data

**`_scan_id`**
- Unique identifier for extraction run
- Groups records from same extraction
- Format: `extraction-YYYYMMDD-HHMMSS`

**`_tenant_id`**
- Organization/tenant identifier
- Enables multi-tenant queries
- Required for data isolation

### Usage Examples

```sql
-- Find latest extraction
SELECT MAX(_extracted_at) as last_extraction
FROM hubspot_deals
WHERE _tenant_id = 'tenant-001';

-- Get all deals from specific scan
SELECT * FROM hubspot_deals
WHERE _scan_id = 'extraction-20240109-143000';

-- Count records per tenant
SELECT 
    _tenant_id,
    COUNT(*) as record_count,
    MAX(_extracted_at) as last_update
FROM hubspot_deals
GROUP BY _tenant_id;
```

---

## DLT Integration

### Write Disposition

**Mode**: `merge`
- Upserts based on primary key (`deal_id`)
- Updates existing records
- Inserts new records
- No duplicates

### State Management

DLT maintains extraction state in:
```
.dlt/
├── state/
│   └── hubspot_deals_pipeline.json
└── config.toml
```

### Schema Evolution

DLT automatically:
- Creates tables if missing
- Adds new columns
- Preserves existing data
- Handles type changes

---

## Sample Queries

### Basic Queries

```sql
-- Get all deals
SELECT * FROM hubspot_deals
ORDER BY created_at DESC
LIMIT 100;

-- Get deals by stage
SELECT 
    deal_name,
    amount,
    stage
FROM hubspot_deals
WHERE stage = 'closedwon'
ORDER BY amount DESC;

-- Get deals by pipeline
SELECT * FROM hubspot_deals
WHERE pipeline = 'default'
AND archived = false;
```

### Aggregation Queries

```sql
-- Total deal value by stage
SELECT 
    stage,
    COUNT(*) as deal_count,
    SUM(amount) as total_value,
    AVG(amount) as avg_value
FROM hubspot_deals
WHERE _tenant_id = 'tenant-001'
GROUP BY stage
ORDER BY total_value DESC;

-- Deals created per month
SELECT 
    DATE_TRUNC('month', created_at) as month,
    COUNT(*) as deals_created,
    SUM(amount) as total_value
FROM hubspot_deals
GROUP BY month
ORDER BY month DESC;

-- Win rate analysis
SELECT 
    COUNT(*) FILTER (WHERE stage = 'closedwon') as won_deals,
    COUNT(*) FILTER (WHERE stage = 'closedlost') as lost_deals,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE stage = 'closedwon') / 
        NULLIF(COUNT(*) FILTER (WHERE stage IN ('closedwon', 'closedlost')), 0),
        2
    ) as win_rate_percent
FROM hubspot_deals
WHERE _tenant_id = 'tenant-001';
```

### ETL Monitoring Queries

```sql
-- Latest extraction info
SELECT 
    _scan_id,
    COUNT(*) as records_extracted,
    MIN(_extracted_at) as extraction_start,
    MAX(_extracted_at) as extraction_end
FROM hubspot_deals
GROUP BY _scan_id
ORDER BY extraction_start DESC
LIMIT 10;

-- Data freshness check
SELECT 
    _tenant_id,
    MAX(_extracted_at) as last_extraction,
    NOW() - MAX(_extracted_at) as time_since_last_extraction,
    COUNT(*) as total_records
FROM hubspot_deals
GROUP BY _tenant_id;

-- Extraction history
SELECT 
    DATE(_extracted_at) as extraction_date,
    COUNT(DISTINCT _scan_id) as extraction_runs,
    COUNT(*) as total_records
FROM hubspot_deals
GROUP BY extraction_date
ORDER BY extraction_date DESC;
```

---

## Data Retention

### Retention Policy

- **Active Deals**: Retained indefinitely
- **Archived Deals**: Configurable retention (default: 90 days)
- **ETL Metadata**: Retained with records

### Cleanup Query

```sql
-- Remove old archived deals
DELETE FROM hubspot_deals
WHERE archived = true
AND _extracted_at < NOW() - INTERVAL '90 days';
```

### Archival Strategy

```sql
-- Archive old deals to separate table
CREATE TABLE hubspot_deals_archive AS
SELECT * FROM hubspot_deals
WHERE _extracted_at < NOW() - INTERVAL '1 year';

-- Remove archived records from main table
DELETE FROM hubspot_deals
WHERE _extracted_at < NOW() - INTERVAL '1 year';
```

---

## Performance Optimization

### Index Usage

```sql
-- Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
WHERE tablename = 'hubspot_deals'
ORDER BY idx_scan DESC;
```

### Table Statistics

```sql
-- Update statistics
ANALYZE hubspot_deals;

-- View table size
SELECT 
    pg_size_pretty(pg_total_relation_size('hubspot_deals')) as total_size,
    pg_size_pretty(pg_relation_size('hubspot_deals')) as table_size,
    pg_size_pretty(pg_indexes_size('hubspot_deals')) as indexes_size;
```

### Vacuum

```sql
-- Regular maintenance
VACUUM ANALYZE hubspot_deals;

-- Full vacuum (requires lock)
VACUUM FULL hubspot_deals;
```

---

## Backup and Recovery

### Backup Commands

```bash
# Full database backup
pg_dump -U postgres -d hubspot_deals_db > backup_$(date +%Y%m%d).sql

# Table-only backup
pg_dump -U postgres -d hubspot_deals_db -t hubspot_deals > hubspot_deals_backup.sql

# Compressed backup
pg_dump -U postgres -d hubspot_deals_db | gzip > backup_$(date +%Y%m%d).sql.gz
```

### Restore Commands

```bash
# Restore full database
psql -U postgres -d hubspot_deals_db < backup_20240109.sql

# Restore compressed backup
gunzip -c backup_20240109.sql.gz | psql -U postgres -d hubspot_deals_db
```

---

## Security

### Access Control

```sql
-- Create read-only user
CREATE USER hubspot_readonly WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE hubspot_deals_db TO hubspot_readonly;
GRANT USAGE ON SCHEMA public TO hubspot_readonly;
GRANT SELECT ON hubspot_deals TO hubspot_readonly;

-- Create read-write user
CREATE USER hubspot_etl WITH PASSWORD 'secure_password';
GRANT CONNECT ON DATABASE hubspot_deals_db TO hubspot_etl;
GRANT USAGE ON SCHEMA public TO hubspot_etl;
GRANT SELECT, INSERT, UPDATE, DELETE ON hubspot_deals TO hubspot_etl;
```

### Row-Level Security

```sql
-- Enable RLS
ALTER TABLE hubspot_deals ENABLE ROW LEVEL SECURITY;

-- Policy for tenant isolation
CREATE POLICY tenant_isolation ON hubspot_deals
    FOR ALL
    USING (_tenant_id = current_setting('app.current_tenant'));

-- Set tenant context
SET app.current_tenant = 'tenant-001';
```

---

## Monitoring

### Key Metrics

```sql
-- Record counts
SELECT COUNT(*) as total_deals FROM hubspot_deals;

-- Deals by tenant
SELECT _tenant_id, COUNT(*) as deal_count
FROM hubspot_deals
GROUP BY _tenant_id;

-- Recent extractions
SELECT 
    _scan_id,
    COUNT(*) as records,
    MAX(_extracted_at) as completed_at
FROM hubspot_deals
GROUP BY _scan_id
ORDER BY completed_at DESC
LIMIT 5;

-- Data quality checks
SELECT 
    COUNT(*) FILTER (WHERE deal_name IS NULL) as missing_names,
    COUNT(*) FILTER (WHERE amount IS NULL) as missing_amounts,
    COUNT(*) FILTER (WHERE stage IS NULL) as missing_stages
FROM hubspot_deals;
```

---

## Database Schema Version

- **Version**: 1.0.0
- **Created**: 2024-01-09
- **Last Updated**: 2024-01-09
- **Compatible With**: PostgreSQL 12+

---

## References

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [DLT Documentation](https://dlthub.com/docs)
- [HubSpot API Documentation](https://developers.hubspot.com/docs/api/crm/deals)

---

**Document Version**: 1.0  
**Last Updated**: 2024-01-09  
**Status**: Production Ready
