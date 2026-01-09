# 📊 HubSpot Deals ETL Service

A robust, production-ready ETL (Extract, Transform, Load) service for extracting deal data from HubSpot CRM API v3 and storing it in a structured database format.

---

## 🎯 Overview

The **HubSpot Deals ETL Service** is a specialized data extraction tool designed to:

- Extract deal data from HubSpot CRM using the official API v3
- Transform and normalize deal information
- Load data into a relational database for analytics and reporting
- Provide real-time progress tracking and status monitoring
- Support batch processing and pagination
- Handle rate limiting and error recovery

### Key Features

✅ **HubSpot CRM API v3 Integration** - Direct integration with HubSpot Deals endpoint  
✅ **Automated Data Extraction** - Scheduled or on-demand deal extraction  
✅ **Progress Tracking** - Real-time monitoring of extraction status  
✅ **Error Handling** - Robust error recovery and retry mechanisms  
✅ **Rate Limit Management** - Automatic handling of API rate limits  
✅ **Flexible Configuration** - JSON-based configuration for custom extraction parameters  
✅ **Database Storage** - Structured storage with optimized indexes  
✅ **RESTful API** - Complete API for managing extractions  

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [HubSpot Developer Setup Guide](#hubspot-developer-setup-guide)
3. [Test Data Setup](#test-data-setup)
4. [Installation](#installation)
5. [Configuration](#configuration)
6. [Environment Variables](#environment-variables)
7. [Running the Service](#running-the-service)
8. [API Endpoints](#api-endpoints)
9. [Database Schema](#database-schema)
10. [HubSpot API Integration](#hubspot-api-integration)
11. [Usage Examples](#usage-examples)
12. [Troubleshooting](#troubleshooting)
13. [Contributing](#contributing)

---

## 🔧 Prerequisites

Before running the HubSpot Deals ETL Service, ensure you have:

### System Requirements
- **Python**: 3.8 or higher
- **Database**: PostgreSQL 12+, MySQL 8+, or SQLite 3+
- **Memory**: Minimum 512MB RAM
- **Disk Space**: 1GB+ for database storage

### HubSpot Requirements
- **HubSpot Account**: Professional or Enterprise tier (recommended)
- **Private App Access Token**: With `crm.objects.deals.read` scope
- **API Access**: Enabled on your HubSpot portal

---

## 🔑 HubSpot Developer Setup Guide

This comprehensive guide will walk you through setting up your HubSpot developer environment and creating the necessary credentials for the ETL service.

### Step 1: Create a HubSpot Developer Account

If you don't already have a HubSpot account, you'll need to create one:

1. **Visit HubSpot Developer Portal**
   - Go to [https://developers.hubspot.com/](https://developers.hubspot.com/)
   - Click **"Get started free"** or **"Sign up"**

2. **Register Your Account**
   - Enter your email address
   - Create a strong password
   - Fill in your company information
   - Accept the terms of service
   - Click **"Create account"**

3. **Verify Your Email**
   - Check your inbox for a verification email from HubSpot
   - Click the verification link
   - Complete the email verification process

4. **Complete Your Profile**
   - Add your name and company details
   - Select your role (Developer, Data Analyst, etc.)
   - Choose your primary use case

### Step 2: Create a HubSpot Test Account

For development and testing, it's recommended to use a separate test account:

1. **Access Developer Test Accounts**
   - Log in to your HubSpot developer account
   - Navigate to [https://app.hubspot.com/signup-hubspot/developers](https://app.hubspot.com/signup-hubspot/developers)
   - Or go to **Settings** → **Account Setup** → **Developer Test Accounts**

2. **Create a New Test Account**
   - Click **"Create test account"** or **"Create app test account"**
   - Enter a name for your test account (e.g., "DLT Deals Extractor Test")
   - Select the account type: **"Standard"** (free tier is sufficient for testing)
   - Click **"Create"**

3. **Access Your Test Account**
   - Once created, you'll see your test account in the list
   - Click **"Open"** to access the test account portal
   - The test account will have a URL like: `https://app.hubspot.com/contacts/12345678/`

4. **Add Sample Deal Data (Optional)**
   - In your test account, navigate to **Sales** → **Deals**
   - Click **"Create deal"** to add sample deals for testing
   - Add at least 5-10 sample deals with different stages and amounts
   - This will help you verify the ETL extraction is working correctly

### Step 3: Create a Private App Named "DLT Deals Extractor"

Private Apps provide secure, token-based authentication for API access:

1. **Navigate to Private Apps**
   - In your HubSpot account (or test account), click the **Settings** icon (gear icon) in the top navigation
   - In the left sidebar, navigate to **Integrations** → **Private Apps**
   - If you don't see this option, ensure you have the necessary permissions (Super Admin or Account Access)

2. **Create a New Private App**
   - Click **"Create a private app"** button
   - If this is your first private app, you may see an introduction screen - click **"Get started"**

3. **Configure Basic Information**
   - **Name**: `DLT Deals Extractor`
   - **Description**: `ETL service for extracting and analyzing HubSpot deal data`
   - **Logo**: (Optional) Upload a logo for easy identification
   - Click **"Next"** or navigate to the **"Scopes"** tab

4. **Configure Required Scopes**
   
   The app needs specific permissions to access deal data:
   
   - In the **"Scopes"** tab, find the **"CRM"** section
   - Locate **"Deals"** under CRM objects
   - Check the following scope:
     - ✅ **`crm.objects.deals.read`** - Read deals and deal properties
   
   **Optional Scopes** (for advanced features):
   - ✅ `crm.schemas.deals.read` - Read deal property definitions
   - ✅ `crm.objects.owners.read` - Read deal owner information
   
   > **Important**: Only request the scopes you actually need. This follows the principle of least privilege and makes your app more secure.

5. **Review and Create**
   - Review the app details and scopes
   - Click **"Create app"** button
   - A confirmation dialog will appear warning you about the access token
   - Click **"Continue creating"**

### Step 4: Generate and Copy the Private App Access Token

1. **Access Token Generation**
   - After creating the app, you'll immediately see the **Access Token**
   - The token will look like: `pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
   - This token is shown **only once** for security reasons

2. **Copy the Access Token**
   - Click **"Show token"** if it's hidden
   - Click the **"Copy"** button next to the token
   - Or manually select and copy the entire token string

3. **Save the Token Securely**
   - **DO NOT** share this token publicly
   - **DO NOT** commit this token to version control (Git)
   - Store it in a password manager or secure note-taking app temporarily

4. **If You Lose the Token**
   - Go back to **Settings** → **Integrations** → **Private Apps**
   - Click on your **"DLT Deals Extractor"** app
   - Click **"Rotate token"** to generate a new one
   - Copy the new token (the old token will be invalidated)

### Step 5: Store Token in Environment Variables

For security best practices, store the access token in environment variables rather than hardcoding it:

#### Option 1: Using .env File (Recommended for Development)

1. **Create a .env file** in your project root directory:
   ```bash
   # Navigate to project root
   cd hubspot_user
   
   # Create .env file (Windows)
   type nul > .env
   
   # Create .env file (Linux/Mac)
   touch .env
   ```

2. **Add the token to .env**:
   ```env
   # HubSpot Configuration
   HUBSPOT_ACCESS_TOKEN=pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
   HUBSPOT_BASE_URL=https://api.hubapi.com
   
   # Database Configuration
   DB_TYPE=postgresql
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=hubspot_deals_db
   DB_USER=your_username
   DB_PASSWORD=your_password
   
   # Extraction Configuration
   BATCH_SIZE=100
   MAX_RETRIES=3
   RETRY_DELAY=5
   
   # Logging
   LOG_LEVEL=INFO
   LOG_FILE=logs/hubspot_deals.log
   ```

3. **Add .env to .gitignore**:
   ```bash
   # Create or edit .gitignore
   echo ".env" >> .gitignore
   ```

4. **Install python-dotenv**:
   ```bash
   pip install python-dotenv
   ```

#### Option 2: System Environment Variables (Recommended for Production)

**Windows (PowerShell):**
```powershell
# Set environment variable for current session
$env:HUBSPOT_ACCESS_TOKEN = "pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

# Set permanently (requires admin privileges)
[System.Environment]::SetEnvironmentVariable("HUBSPOT_ACCESS_TOKEN", "pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "User")
```

**Windows (Command Prompt):**
```cmd
# Set environment variable for current session
set HUBSPOT_ACCESS_TOKEN=pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# Set permanently
setx HUBSPOT_ACCESS_TOKEN "pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
```

**Linux/Mac (Bash):**
```bash
# Set environment variable for current session
export HUBSPOT_ACCESS_TOKEN="pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"

# Add to ~/.bashrc or ~/.zshrc for persistence
echo 'export HUBSPOT_ACCESS_TOKEN="pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"' >> ~/.bashrc
source ~/.bashrc
```

#### Option 3: Docker Environment Variables

If using Docker:
```bash
docker run -d \
  -p 8000:8000 \
  -e HUBSPOT_ACCESS_TOKEN="pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -e DB_HOST="your_db_host" \
  --name hubspot-deals-etl \
  hubspot-deals-etl
```

Or use a docker-compose.yml:
```yaml
version: '3.8'
services:
  hubspot-etl:
    image: hubspot-deals-etl
    ports:
      - "8000:8000"
    environment:
      - HUBSPOT_ACCESS_TOKEN=${HUBSPOT_ACCESS_TOKEN}
      - DB_HOST=postgres
      - DB_NAME=hubspot_deals_db
    env_file:
      - .env
```

### Step 6: Verify Your Setup

Test your HubSpot API access:

```bash
# Test API connection
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=1' \
  --header 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

**Expected Response:**
```json
{
  "results": [
    {
      "id": "12345678901",
      "properties": {
        "dealname": "Sample Deal",
        "amount": "10000",
        "dealstage": "appointmentscheduled"
      }
    }
  ]
}
```

**If you get an error:**
- **401 Unauthorized**: Check your access token is correct
- **403 Forbidden**: Verify the `crm.objects.deals.read` scope is enabled
- **404 Not Found**: Ensure you have at least one deal in your HubSpot account

### Security Best Practices

1. **Never Commit Tokens to Git**
   - Always add `.env` to `.gitignore`
   - Use environment variables or secret management tools
   - Rotate tokens regularly (every 90 days recommended)

2. **Use Different Tokens for Different Environments**
   - Development: Use test account token
   - Staging: Use staging account token
   - Production: Use production account token with restricted scopes

3. **Monitor Token Usage**
   - Regularly check your private app's usage in HubSpot
   - Set up alerts for unusual API activity
   - Review API logs for unauthorized access attempts

4. **Rotate Tokens Periodically**
   - Go to **Settings** → **Integrations** → **Private Apps**
   - Click on your app → **"Rotate token"**
   - Update your environment variables with the new token

### Troubleshooting HubSpot Setup

#### Issue: "Private Apps" option not visible
**Solution**: You need Super Admin or Account Access permissions. Contact your HubSpot account administrator.

#### Issue: Cannot create test account
**Solution**: Test accounts are limited. Check if you've reached your limit or contact HubSpot support.

#### Issue: Token authentication fails
**Solution**: 
- Verify token is copied correctly (no extra spaces)
- Check token hasn't been rotated or deleted
- Ensure the private app is still active

#### Issue: No deals returned from API
**Solution**:
- Add sample deals to your HubSpot account
- Check the `archived` parameter in your API request
- Verify you're using the correct HubSpot account

---

## 🧪 Test Data Setup

Before running the ETL service, it's recommended to create test deals in your HubSpot account to verify the extraction process.

### Creating Test Deals in HubSpot

Follow these steps to create 5 test deals with different stages and amounts:

#### Step 1: Navigate to Deals

1. Log in to your HubSpot test account
2. Click **Sales** in the top navigation
3. Select **Deals** from the dropdown menu
4. Click the **"Create deal"** button (top right)

#### Step 2: Create Test Deal #1 - Qualified Lead

**Deal Information:**
- **Deal Name**: `Enterprise CRM Implementation`
- **Amount**: `$5,000`
- **Deal Stage**: `qualifiedtobuy` (or "Qualified to Buy")
- **Pipeline**: `default` (or your default sales pipeline)
- **Close Date**: Set to 30 days from today
- **Description**: `Small business CRM implementation project. Initial consultation completed, budget confirmed.`

**Steps:**
1. Enter the deal name in the "Deal name" field
2. Set the amount to `5000`
3. Select the deal stage: **"Qualified to Buy"**
4. Set close date: Click the calendar and select a date 30 days ahead
5. Add the description in the description field
6. Click **"Create"** button
7. **Record the Deal ID**: After creation, the URL will show the deal ID (e.g., `https://app.hubspot.com/contacts/12345678/deal/987654321/`) - Record `987654321`

#### Step 3: Create Test Deal #2 - Presentation Scheduled

**Deal Information:**
- **Deal Name**: `Marketing Automation Platform`
- **Amount**: `$25,000`
- **Deal Stage**: `presentationscheduled` (or "Presentation Scheduled")
- **Pipeline**: `default`
- **Close Date**: Set to 45 days from today
- **Description**: `Mid-market company needs marketing automation. Demo scheduled for next week.`

**Steps:**
1. Click **"Create deal"** again
2. Enter deal details as specified above
3. Select stage: **"Presentation Scheduled"**
4. Set close date: 45 days from today
5. Click **"Create"**
6. **Record the Deal ID** from the URL

#### Step 4: Create Test Deal #3 - Closed Won

**Deal Information:**
- **Deal Name**: `Sales Analytics Dashboard`
- **Amount**: `$50,000`
- **Deal Stage**: `closedwon` (or "Closed Won")
- **Pipeline**: `default`
- **Close Date**: Set to today's date (or a recent past date)
- **Description**: `Enterprise sales analytics solution. Contract signed, implementation starting next month.`

**Steps:**
1. Click **"Create deal"**
2. Enter deal details as specified
3. Select stage: **"Closed Won"**
4. Set close date: Today's date
5. Click **"Create"**
6. **Record the Deal ID**

#### Step 5: Create Test Deal #4 - Closed Lost

**Deal Information:**
- **Deal Name**: `Customer Support Portal`
- **Amount**: `$75,000`
- **Deal Stage**: `closedlost` (or "Closed Lost")
- **Pipeline**: `default`
- **Close Date**: Set to 7 days ago
- **Description**: `Customer support portal project. Lost to competitor due to pricing.`

**Steps:**
1. Click **"Create deal"**
2. Enter deal details
3. Select stage: **"Closed Lost"**
4. Set close date: 7 days in the past
5. Click **"Create"**
6. **Record the Deal ID**

#### Step 6: Create Test Deal #5 - Decision Maker Bought In

**Deal Information:**
- **Deal Name**: `Enterprise Data Warehouse`
- **Amount**: `$100,000`
- **Deal Stage**: `decisionmakerboughtin` (or "Decision Maker Bought In")
- **Pipeline**: `default`
- **Close Date**: Set to 60 days from today
- **Description**: `Large enterprise data warehouse project. C-level approval received, finalizing contract details.`

**Steps:**
1. Click **"Create deal"**
2. Enter deal details
3. Select stage: **"Decision Maker Bought In"** (or similar advanced stage)
4. Set close date: 60 days from today
5. Click **"Create"**
6. **Record the Deal ID**

### Test Deals Summary Table

After creating all deals, you should have the following test data:

| # | Deal Name | Amount | Stage | Close Date | Deal ID |
|---|-----------|--------|-------|------------|---------|
| 1 | Enterprise CRM Implementation | $5,000 | Qualified to Buy | +30 days | ___________ |
| 2 | Marketing Automation Platform | $25,000 | Presentation Scheduled | +45 days | ___________ |
| 3 | Sales Analytics Dashboard | $50,000 | Closed Won | Today | ___________ |
| 4 | Customer Support Portal | $75,000 | Closed Lost | -7 days | ___________ |
| 5 | Enterprise Data Warehouse | $100,000 | Decision Maker Bought In | +60 days | ___________ |

**Total Pipeline Value**: $255,000

### Verification Checklist

Use this checklist to verify your test data setup:

#### ✅ Pre-Extraction Verification

- [ ] All 5 test deals are visible in HubSpot Deals view
- [ ] Each deal has a unique name
- [ ] All amounts are set correctly ($5K, $25K, $50K, $75K, $100K)
- [ ] Deal stages are different for each deal
- [ ] Close dates are set appropriately
- [ ] Descriptions are added to all deals
- [ ] All Deal IDs are recorded in the table above

#### ✅ API Access Verification

Test that your API token can access the deals:

```bash
# Replace YOUR_ACCESS_TOKEN with your actual token
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=10&properties=dealname,amount,dealstage,pipeline,closedate' \
  --header 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

**Expected Result**: You should see all 5 test deals in the JSON response.

#### ✅ Post-Extraction Verification

After running the ETL service:

- [ ] Extraction completed successfully (status: `completed`)
- [ ] Total deals extracted: 5 (or more if you have additional deals)
- [ ] All deal names match the test data
- [ ] All amounts are correct in the database
- [ ] Deal stages are properly mapped
- [ ] Close dates are accurate
- [ ] No extraction errors in logs

#### ✅ Database Verification

Query the database to verify extracted data:

```sql
-- Check total deals extracted
SELECT COUNT(*) as total_deals FROM hubspot_deals;
-- Expected: 5 (or more)

-- Verify deal amounts
SELECT deal_name, amount, stage, close_date 
FROM hubspot_deals 
ORDER BY amount;
-- Expected: All 5 deals with correct amounts

-- Check stage distribution
SELECT stage, COUNT(*) as count 
FROM hubspot_deals 
GROUP BY stage;
-- Expected: Different stages represented

-- Verify total pipeline value
SELECT SUM(amount) as total_value FROM hubspot_deals;
-- Expected: $255,000 (or more if additional deals exist)
```

### Troubleshooting Test Data

#### Issue: Deals not appearing in API response
**Solution**:
- Verify deals are not archived in HubSpot
- Check API token has `crm.objects.deals.read` scope
- Ensure you're querying the correct HubSpot account

#### Issue: Deal stages don't match
**Solution**:
- HubSpot stage IDs may vary by account
- Use the exact stage names from your HubSpot pipeline
- Check pipeline configuration in HubSpot settings

#### Issue: Amounts showing as null
**Solution**:
- Ensure amount field is filled in HubSpot
- Check that amount is included in the `properties` parameter
- Verify numeric values don't have currency symbols in HubSpot

#### Issue: Close dates are incorrect
**Solution**:
- Verify timezone settings in HubSpot account
- Check date format in API response (ISO 8601)
- Ensure close date field is populated in HubSpot

### Additional Test Scenarios

For more comprehensive testing, consider adding:

1. **Archived Deal**: Create and archive a deal to test the `archived` filter
2. **Multiple Pipelines**: If you have multiple pipelines, create deals in each
3. **Custom Properties**: Add custom deal properties and include them in extraction
4. **Large Dataset**: Create 100+ deals to test pagination
5. **Special Characters**: Test deal names with special characters (e.g., `Deal #1 - "Test"`)

---

## 📦 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd hubspot_user
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Database

**PostgreSQL:**
```bash
createdb hubspot_deals_db
```

**MySQL:**
```bash
mysql -u root -p
CREATE DATABASE hubspot_deals_db;
```

**SQLite:**
```bash
# SQLite database will be created automatically
```

### 5. Run Database Migrations
```bash
# Initialize database schema
python -m hubspot_user.db.init_db
```

---

## ⚙️ Configuration

### Configuration File

Create a `config.json` file in the root directory:

```json
{
  "hubspot": {
    "access_token": "YOUR_PRIVATE_APP_ACCESS_TOKEN",
    "base_url": "https://api.hubapi.com",
    "api_version": "v3"
  },
  "database": {
    "type": "postgresql",
    "host": "localhost",
    "port": 5432,
    "database": "hubspot_deals_db",
    "username": "your_username",
    "password": "your_password"
  },
  "extraction": {
    "batch_size": 100,
    "max_retries": 3,
    "retry_delay": 5,
    "rate_limit_delay": 1
  },
  "logging": {
    "level": "INFO",
    "file": "logs/hubspot_deals.log"
  }
}
```

### Configuration Parameters

#### HubSpot Configuration
- `access_token`: Your HubSpot Private App Access Token
- `base_url`: HubSpot API base URL (default: `https://api.hubapi.com`)
- `api_version`: API version (default: `v3`)

#### Database Configuration
- `type`: Database type (`postgresql`, `mysql`, or `sqlite`)
- `host`: Database host (for PostgreSQL/MySQL)
- `port`: Database port
- `database`: Database name
- `username`: Database username
- `password`: Database password

#### Extraction Configuration
- `batch_size`: Number of deals to fetch per API request (max: 100)
- `max_retries`: Maximum retry attempts for failed requests
- `retry_delay`: Delay between retries (seconds)
- `rate_limit_delay`: Delay between API requests (seconds)

---

## 🔐 Environment Variables

For production deployments, use environment variables instead of config files:

```bash
# HubSpot Configuration
export HUBSPOT_ACCESS_TOKEN="your_access_token"
export HUBSPOT_BASE_URL="https://api.hubapi.com"

# Database Configuration
export DB_TYPE="postgresql"
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="hubspot_deals_db"
export DB_USER="your_username"
export DB_PASSWORD="your_password"

# Extraction Configuration
export BATCH_SIZE="100"
export MAX_RETRIES="3"
export RETRY_DELAY="5"

# Logging
export LOG_LEVEL="INFO"
export LOG_FILE="logs/hubspot_deals.log"
```

### Using .env File

Create a `.env` file in the root directory:

```env
# HubSpot Configuration
HUBSPOT_ACCESS_TOKEN=your_access_token
HUBSPOT_BASE_URL=https://api.hubapi.com

# Database Configuration
DB_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=hubspot_deals_db
DB_USER=your_username
DB_PASSWORD=your_password

# Extraction Configuration
BATCH_SIZE=100
MAX_RETRIES=3
RETRY_DELAY=5

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/hubspot_deals.log
```

Load environment variables:
```bash
# Install python-dotenv
pip install python-dotenv

# The service will automatically load .env file
```

---

## 🚀 Running the Service

### Development Mode

```bash
# Start the service
python -m hubspot_user.main

# Or with uvicorn (for FastAPI-based services)
uvicorn hubspot_user.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
# Using gunicorn (recommended for production)
gunicorn hubspot_user.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Using systemd service
sudo systemctl start hubspot-deals-etl
sudo systemctl enable hubspot-deals-etl
```

### Docker Deployment

```bash
# Build Docker image
docker build -t hubspot-deals-etl .

# Run container
docker run -d \
  -p 8000:8000 \
  -e HUBSPOT_ACCESS_TOKEN=your_token \
  -e DB_HOST=your_db_host \
  --name hubspot-deals-etl \
  hubspot-deals-etl
```

### Service Health Check

```bash
# Check if service is running
curl http://localhost:8000/health

# Expected response:
# {"status": "healthy", "service": "HubSpot Deals ETL", "version": "1.0.0"}
```

---

## 📡 API Endpoints

### Base URL
```
http://localhost:8000
```

### Endpoints Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/scan/start` | Start a new deal extraction |
| GET | `/scan/status/{scan_id}` | Get extraction status |
| GET | `/scan/result/{scan_id}` | Get extraction results |
| POST | `/scan/cancel/{scan_id}` | Cancel ongoing extraction |
| DELETE | `/scan/remove/{scan_id}` | Remove extraction and data |
| GET | `/scan/download/{scan_id}/{format}` | Download results (json/csv/excel) |
| GET | `/health` | Service health check |
| GET | `/stats` | Service statistics |

### Example: Start Extraction

```bash
curl -X POST "http://localhost:8000/scan/start" \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "scanId": "deals-extraction-2024-01",
      "type": ["hubspot_deals"],
      "auth": {
        "access_token": "YOUR_ACCESS_TOKEN"
      },
      "properties": [
        "dealname",
        "amount",
        "dealstage",
        "pipeline",
        "createdate",
        "closedate"
      ],
      "archived": false
    }
  }'
```

### Example: Get Status

```bash
curl "http://localhost:8000/scan/status/deals-extraction-2024-01"
```

### Example: Get Results

```bash
curl "http://localhost:8000/scan/result/deals-extraction-2024-01?page=1&page_size=100"
```

For complete API documentation, see [API-DOCS.md](./APi-DOCS.md)

---

## 🗄️ Database Schema

### Tables

#### 1. scan_jobs
Tracks extraction job status and metadata.

| Column | Type | Description |
|--------|------|-------------|
| id | String | Unique job identifier |
| scan_id | String | User-defined scan identifier |
| status | String | Job status (pending/running/completed/failed) |
| started_at | DateTime | Job start time |
| completed_at | DateTime | Job completion time |
| total_items | Integer | Total deals to process |
| processed_items | Integer | Deals processed |

#### 2. hubspot_deals
Stores extracted deal data.

| Column | Type | Description |
|--------|------|-------------|
| id | String | Unique record identifier |
| scan_job_id | String | Foreign key to scan_jobs |
| deal_id | String | HubSpot deal ID |
| deal_name | String | Deal name |
| amount | Decimal | Deal value |
| stage | String | Current deal stage |
| pipeline | String | Pipeline identifier |
| created_at | DateTime | Deal creation date |
| updated_at | DateTime | Last update date |

For complete schema documentation, see [DATABASE-DESIGN-DOCS.md](./DATABASE-DESIGN-DOCS.md)

---

## 🔌 HubSpot API Integration

### API Source

**HubSpot CRM API v3 - Deals Endpoint**

- **Base URL**: `https://api.hubapi.com`
- **Endpoint**: `GET /crm/v3/objects/deals`
- **Authentication**: Private App Access Token
- **Rate Limits**: 100 requests per 10 seconds (standard tier)

### Authentication

```http
Authorization: Bearer <PRIVATE_APP_ACCESS_TOKEN>
Content-Type: application/json
```

### Sample Request

```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=100&properties=dealname,amount,dealstage,pipeline' \
  --header 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

### Sample Response

```json
{
  "results": [
    {
      "id": "12345678901",
      "properties": {
        "dealname": "Enterprise Software License",
        "amount": "50000",
        "dealstage": "closedwon",
        "pipeline": "default",
        "createdate": "2024-01-10T14:30:00.000Z",
        "closedate": "2024-03-15T00:00:00.000Z"
      },
      "createdAt": "2024-01-10T14:30:00.000Z",
      "updatedAt": "2024-03-15T10:25:30.000Z"
    }
  ],
  "paging": {
    "next": {
      "after": "NTI1Cg%3D%3D"
    }
  }
}
```

### Pagination

The service automatically handles pagination using the `after` cursor from HubSpot API responses.

### Rate Limiting

- **Standard Tier**: 100 requests per 10 seconds
- **Automatic Handling**: Service implements exponential backoff on 429 responses
- **Configurable Delays**: Adjust `rate_limit_delay` in configuration

### Error Handling

| Status Code | Description | Service Action |
|-------------|-------------|----------------|
| 401 | Unauthorized | Log error, mark job as failed |
| 403 | Forbidden | Check permissions, mark job as failed |
| 429 | Rate Limited | Wait and retry with exponential backoff |
| 500 | Server Error | Retry with backoff, log error |

For complete API integration details, see [INTEGRATION-DOCS.md](./INTEGRATION-DOCS.md)

---

## 💡 Usage Examples

### Basic Extraction

```python
import requests

# Start extraction
response = requests.post(
    "http://localhost:8000/scan/start",
    json={
        "config": {
            "scanId": "my-deals-extraction",
            "type": ["hubspot_deals"],
            "auth": {
                "access_token": "your_token"
            }
        }
    }
)

scan_id = response.json()["scanId"]
print(f"Extraction started: {scan_id}")

# Monitor progress
import time
while True:
    status = requests.get(f"http://localhost:8000/scan/status/{scan_id}").json()
    print(f"Status: {status['status']} - {status.get('progress', {})}")
    
    if status["status"] in ["completed", "failed"]:
        break
    
    time.sleep(5)

# Get results
results = requests.get(f"http://localhost:8000/scan/result/{scan_id}").json()
print(f"Extracted {results['total_count']} deals")
```

### Scheduled Extraction

```python
from apscheduler.schedulers.blocking import BlockingScheduler
import requests

def run_daily_extraction():
    """Run daily deal extraction"""
    response = requests.post(
        "http://localhost:8000/scan/start",
        json={
            "config": {
                "scanId": f"daily-deals-{datetime.now().strftime('%Y%m%d')}",
                "type": ["hubspot_deals"]
            }
        }
    )
    print(f"Daily extraction started: {response.json()}")

# Schedule daily at 2 AM
scheduler = BlockingScheduler()
scheduler.add_job(run_daily_extraction, 'cron', hour=2)
scheduler.start()
```

### Export to CSV

```bash
# Download results as CSV
curl "http://localhost:8000/scan/download/my-deals-extraction/csv" \
  -o deals_export.csv
```

---

## 🔍 Troubleshooting

### Common Issues

#### 1. Authentication Failed (401)
**Problem**: Invalid or expired access token  
**Solution**: 
- Verify access token in configuration
- Regenerate token in HubSpot Private Apps settings
- Check token has `crm.objects.deals.read` scope

#### 2. Rate Limit Exceeded (429)
**Problem**: Too many API requests  
**Solution**:
- Increase `rate_limit_delay` in configuration
- Reduce `batch_size` to make fewer requests
- Wait for rate limit window to reset (10 seconds)

#### 3. Database Connection Error
**Problem**: Cannot connect to database  
**Solution**:
- Verify database credentials in configuration
- Check database server is running
- Ensure database exists and user has permissions

#### 4. No Deals Extracted
**Problem**: Extraction completes but no deals found  
**Solution**:
- Verify deals exist in HubSpot portal
- Check `archived` filter setting
- Verify API token has correct permissions

#### 5. Extraction Stuck in "Running" Status
**Problem**: Job doesn't complete  
**Solution**:
- Check service logs for errors
- Verify network connectivity to HubSpot API
- Cancel and restart the extraction

### Logging

View service logs:
```bash
# Tail logs in real-time
tail -f logs/hubspot_deals.log

# Search for errors
grep ERROR logs/hubspot_deals.log

# View last 100 lines
tail -n 100 logs/hubspot_deals.log
```

### Debug Mode

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
python -m hubspot_user.main
```

---

## 📚 Additional Documentation

- **[API Documentation](./APi-DOCS.md)** - Complete API reference
- **[Integration Guide](./INTEGRATION-DOCS.md)** - HubSpot API integration details
- **[Database Schema](./DATABASE-DESIGN-DOCS.md)** - Database design and queries

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 📞 Support

For issues, questions, or feature requests:
- **GitHub Issues**: [Create an issue](https://github.com/your-repo/issues)
- **Documentation**: Check the docs folder
- **HubSpot API**: [HubSpot Developer Documentation](https://developers.hubspot.com/docs/api/crm/deals)

---

## 🎉 Acknowledgments

- HubSpot for providing the CRM API v3
- The open-source community for excellent Python libraries
- Contributors and users of this service

---

**Version**: 1.0.0  
**Last Updated**: 2024-01-09  
**Maintained By**: Your Team/Organization
