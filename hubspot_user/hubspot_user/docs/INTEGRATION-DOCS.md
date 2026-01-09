# 📋 HubSpot Deals ETL Service - Integration with HubSpot CRM API v3

This document explains the HubSpot CRM API v3 Deals endpoint required by the HubSpot Deals ETL Service to extract deal data from HubSpot instances.

---

## 📋 Overview

The HubSpot Deals ETL Service integrates with HubSpot CRM API v3 endpoints to extract deal information. Below are the required and optional endpoints:

### ✅ **Required Endpoint (Essential)**
| **API Endpoint**                    | **Purpose**                          | **Version** | **Required Permissions** | **Usage**    |
|-------------------------------------|--------------------------------------|-------------|--------------------------|-----------------|
| `/crm/v3/objects/deals`             | Search and list deals                | v3          | `crm.objects.deals.read` | **Required** |

### 🔧 **Optional Endpoints (Advanced Features)**
| **API Endpoint**                    | **Purpose**                          | **Version** | **Required Permissions** | **Usage**    |
|-------------------------------------|--------------------------------------|-------------|--------------------------|-----------------|
| `/crm/v3/objects/deals/{dealId}`    | Get detailed deal information        | v3          | `crm.objects.deals.read` | Optional     |
| `/crm/v3/objects/deals/batch/read`  | Batch read multiple deals            | v3          | `crm.objects.deals.read` | Optional     |
| `/crm/v3/pipelines/deals`           | Get deal pipeline configurations     | v3          | `crm.objects.deals.read` | Optional     |

### 🎯 **Recommendation**
**Start with only the required endpoint.** The `/crm/v3/objects/deals` endpoint provides all essential deal data needed for basic deal analytics and extraction.

---

## 🔐 Authentication Requirements

### **Private App Access Token Authentication**
```http
Authorization: Bearer <PRIVATE_APP_ACCESS_TOKEN>
Content-Type: application/json
```

### **Required Permissions**
- **crm.objects.deals.read**: Read access to deals
- **crm.schemas.deals.read**: Read deal properties schema (optional, for advanced features)

---

## 🌐 HubSpot API Endpoints

### 🎯 **PRIMARY ENDPOINT (Required for Basic Deal Extraction)**

### 1. **Get Deals** - `/crm/v3/objects/deals` ✅ **REQUIRED**

**Purpose**: Get paginated list of all deals - **THIS IS ALL YOU NEED FOR BASIC DEAL EXTRACTION**

**Method**: `GET`

**URL**: `https://api.hubapi.com/crm/v3/objects/deals`

**Query Parameters**:
```
?limit=100&after=<cursor>&properties=dealname,amount,dealstage,pipeline,createdate,closedate&archived=false
```

**Request Example**:
```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=100&properties=dealname,amount,dealstage,pipeline,createdate,closedate&archived=false' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

**Response Structure** (Contains ALL essential deal data):
```json
{
  "results": [
    {
      "id": "12345678901",
      "properties": {
        "amount": "50000",
        "closedate": "2024-03-15T00:00:00.000Z",
        "createdate": "2024-01-10T14:30:00.000Z",
        "dealname": "Enterprise Software License",
        "dealstage": "closedwon",
        "hs_lastmodifieddate": "2024-03-15T10:25:30.000Z",
        "pipeline": "default"
      },
      "createdAt": "2024-01-10T14:30:00.000Z",
      "updatedAt": "2024-03-15T10:25:30.000Z",
      "archived": false
    },
    {
      "id": "12345678902",
      "properties": {
        "amount": "25000",
        "closedate": null,
        "createdate": "2024-02-05T09:15:00.000Z",
        "dealname": "Consulting Services Q1",
        "dealstage": "qualifiedtobuy",
        "hs_lastmodifieddate": "2024-02-20T16:45:00.000Z",
        "pipeline": "default"
      },
      "createdAt": "2024-02-05T09:15:00.000Z",
      "updatedAt": "2024-02-20T16:45:00.000Z",
      "archived": false
    }
  ],
  "paging": {
    "next": {
      "after": "NTI1Cg%3D%3D",
      "link": "https://api.hubapi.com/crm/v3/objects/deals?limit=100&after=NTI1Cg%3D%3D"
    }
  }
}
```

**✅ This endpoint provides ALL the default deal fields:**
- Deal ID, Deal Name, Amount
- Deal Stage, Pipeline
- Create Date, Close Date, Last Modified Date
- Archived status
- Custom properties (when specified in query parameters)

**Query Parameters Details**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `limit` | integer | No | Number of results per page (max: 100, default: 10) |
| `after` | string | No | Pagination cursor from previous response |
| `properties` | string | No | Comma-separated list of properties to return |
| `archived` | boolean | No | Include archived deals (default: false) |

**Common Properties to Request**:
- `dealname` - Name of the deal
- `amount` - Deal amount/value
- `dealstage` - Current stage in pipeline
- `pipeline` - Pipeline ID
- `closedate` - Expected or actual close date
- `createdate` - Deal creation date
- `hs_lastmodifieddate` - Last modification timestamp
- `hubspot_owner_id` - Deal owner ID

**Rate Limit**: 100 requests per 10 seconds (standard tier)

---

## 🔧 **OPTIONAL ENDPOINTS (Advanced Features Only)**

> **⚠️ Note**: These endpoints are NOT required for basic deal extraction. Only implement if you need advanced deal analytics like batch processing, detailed deal metadata, or pipeline configuration.

### 2. **Get Deal Details** - `/crm/v3/objects/deals/{dealId}` 🔧 **OPTIONAL**

**Purpose**: Get detailed information for a specific deal

**When to use**: Only if you need additional deal metadata not available in the list endpoint

**Method**: `GET`

**URL**: `https://api.hubapi.com/crm/v3/objects/deals/{dealId}`

**Request Example**:
```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals/12345678901?properties=dealname,amount,dealstage,pipeline' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

**Response Structure**:
```json
{
  "id": "12345678901",
  "properties": {
    "amount": "50000",
    "closedate": "2024-03-15T00:00:00.000Z",
    "createdate": "2024-01-10T14:30:00.000Z",
    "dealname": "Enterprise Software License",
    "dealstage": "closedwon",
    "hs_lastmodifieddate": "2024-03-15T10:25:30.000Z",
    "pipeline": "default",
    "hubspot_owner_id": "123456"
  },
  "createdAt": "2024-01-10T14:30:00.000Z",
  "updatedAt": "2024-03-15T10:25:30.000Z",
  "archived": false
}
```

---

### 3. **Batch Read Deals** - `/crm/v3/objects/deals/batch/read` 🔧 **OPTIONAL**

**Purpose**: Read multiple deals in a single request

**When to use**: Only if you need to fetch specific deals by ID in bulk

**Method**: `POST`

**URL**: `https://api.hubapi.com/crm/v3/objects/deals/batch/read`

**Request Example**:
```bash
curl --request POST \
  --url 'https://api.hubapi.com/crm/v3/objects/deals/batch/read' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json' \
  --data '{
    "properties": ["dealname", "amount", "dealstage", "pipeline"],
    "inputs": [
      {"id": "12345678901"},
      {"id": "12345678902"}
    ]
  }'
```

**Response Structure**:
```json
{
  "status": "COMPLETE",
  "results": [
    {
      "id": "12345678901",
      "properties": {
        "amount": "50000",
        "dealname": "Enterprise Software License",
        "dealstage": "closedwon",
        "pipeline": "default"
      }
    },
    {
      "id": "12345678902",
      "properties": {
        "amount": "25000",
        "dealname": "Consulting Services Q1",
        "dealstage": "qualifiedtobuy",
        "pipeline": "default"
      }
    }
  ]
}
```

---

### 4. **Get Deal Pipelines** - `/crm/v3/pipelines/deals` 🔧 **OPTIONAL**

**Purpose**: Get deal pipeline configurations and stages

**When to use**: Only if you need pipeline metadata and stage definitions

**Method**: `GET`

**URL**: `https://api.hubapi.com/crm/v3/pipelines/deals`

**Request Example**:
```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/pipelines/deals' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

**Response Structure**:
```json
{
  "results": [
    {
      "id": "default",
      "label": "Sales Pipeline",
      "displayOrder": 0,
      "stages": [
        {
          "id": "appointmentscheduled",
          "label": "Appointment Scheduled",
          "displayOrder": 0,
          "metadata": {
            "probability": "0.2"
          }
        },
        {
          "id": "qualifiedtobuy",
          "label": "Qualified to Buy",
          "displayOrder": 1,
          "metadata": {
            "probability": "0.4"
          }
        },
        {
          "id": "closedwon",
          "label": "Closed Won",
          "displayOrder": 5,
          "metadata": {
            "probability": "1.0"
          }
        }
      ]
    }
  ]
}
```

---

## 📊 Data Extraction Flow

### 🎯 **SIMPLE FLOW (Recommended - Using Only Required Endpoint)**

### **Single Endpoint Approach - `/crm/v3/objects/deals` Only**
```python
import requests

def extract_all_deals_simple(access_token):
    """Extract all deals using only the /crm/v3/objects/deals endpoint"""
    base_url = "https://api.hubapi.com"
    endpoint = "/crm/v3/objects/deals"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    params = {
        "limit": 100,
        "properties": "dealname,amount,dealstage,pipeline,createdate,closedate,hs_lastmodifieddate",
        "archived": "false"
    }
    
    all_deals = []
    after = None
    
    while True:
        if after:
            params["after"] = after
        
        response = requests.get(
            f"{base_url}{endpoint}",
            headers=headers,
            params=params
        )
        
        if response.status_code != 200:
            print(f"Error: {response.status_code} - {response.text}")
            break
        
        data = response.json()
        deals = data.get("results", [])
        
        if not deals:  # No more deals
            break
            
        all_deals.extend(deals)
        
        # Check if there's a next page
        paging = data.get("paging", {})
        if "next" in paging:
            after = paging["next"]["after"]
        else:
            break
    
    return all_deals

# This gives you ALL essential deal data:
# - id, dealname, amount
# - dealstage, pipeline
# - createdate, closedate, hs_lastmodifieddate
```

---

### 🔧 **ADVANCED FLOW (Optional - Multiple Endpoints)**

> **⚠️ Only use this if you need pipeline metadata or batch processing**

### **Step 1: Get Pipeline Configurations (Optional)**
```python
def get_pipelines(access_token):
    """Get all deal pipelines and their stages"""
    response = requests.get(
        "https://api.hubapi.com/crm/v3/pipelines/deals",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
    )
    return response.json()
```

### **Step 2: Batch Deal Retrieval (Optional)**
```python
def batch_read_deals(access_token, deal_ids):
    """Read multiple deals in a single request"""
    response = requests.post(
        "https://api.hubapi.com/crm/v3/objects/deals/batch/read",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        },
        json={
            "properties": ["dealname", "amount", "dealstage", "pipeline"],
            "inputs": [{"id": deal_id} for deal_id in deal_ids]
        }
    )
    return response.json()
```

---

## ⚡ Performance Considerations

### **Rate Limiting**
- **Standard Tier**: 100 requests per 10 seconds per access token
- **Professional/Enterprise**: Higher limits available
- **Best Practice**: Implement exponential backoff on 429 responses

### **Batch Processing**
- **Recommended Batch Size**: 100 deals per request (API maximum)
- **Concurrent Requests**: Max 10 parallel requests recommended
- **Request Interval**: 100ms between requests to stay under rate limits

### **Error Handling**
```http
# Rate limit exceeded
HTTP/429 Too Many Requests
Retry-After: 1

# Authentication failed  
HTTP/401 Unauthorized
{
  "status": "error",
  "message": "Invalid access token",
  "category": "INVALID_AUTHENTICATION"
}

# Insufficient permissions
HTTP/403 Forbidden
{
  "status": "error",
  "message": "This access token does not have the required scopes",
  "category": "MISSING_SCOPES"
}

# Deal not found
HTTP/404 Not Found
{
  "status": "error",
  "message": "resource not found",
  "category": "OBJECT_NOT_FOUND"
}

# Server error
HTTP/500 Internal Server Error
{
  "status": "error",
  "message": "An internal error occurred",
  "category": "INTERNAL_SERVER_ERROR"
}
```

---

## 🔒 Security Requirements

### **API Token Permissions**

#### ✅ **Required (Minimum Permissions)**
```
Required Scopes:
- crm.objects.deals.read (for basic deal information)
```

#### 🔧 **Optional (Advanced Features)**
```
Additional Scopes (only if using optional endpoints):
- crm.schemas.deals.read (for deal property schema)
- crm.objects.owners.read (for owner information)
```

### **Creating a Private App**

1. Navigate to **Settings** → **Integrations** → **Private Apps**
2. Click **Create a private app**
3. Configure scopes:
   - Select `crm.objects.deals.read`
4. Click **Create app**
5. Copy the access token securely

---

## 📈 Monitoring & Debugging

### **Request Headers for Debugging**
```http
Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN
Content-Type: application/json
User-Agent: HubSpotDealsETL/1.0
```

### **Response Validation**
```python
def validate_deal_response(deal_data):
    """Validate deal response structure"""
    required_fields = ["id", "properties", "createdAt", "updatedAt"]
    for field in required_fields:
        if field not in deal_data:
            raise ValueError(f"Missing required field: {field}")
    
    # Validate deal has essential properties
    properties = deal_data.get("properties", {})
    if "dealname" not in properties:
        print(f"Warning: Deal {deal_data['id']} missing dealname")
```

### **API Usage Metrics**
- Track requests per 10-second window
- Monitor response times
- Log rate limit headers
- Track authentication failures

---

## 🧪 Testing API Integration

### **Test Authentication**
```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=1' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

### **Test Deal Retrieval**
```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=5&properties=dealname,amount,dealstage' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN' \
  --header 'Content-Type: application/json'
```

### **Test Pagination**
```bash
# First page
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=2' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN'

# Use the 'after' cursor from the response for the next page
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=2&after=CURSOR_VALUE' \
  --header 'Authorization: Bearer YOUR_PRIVATE_APP_ACCESS_TOKEN'
```

---

## 🚨 Common Issues & Solutions

### **Issue**: 401 Unauthorized
**Solution**: Verify access token is valid and not expired
```bash
# Test token validity
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=1' \
  --header 'Authorization: Bearer YOUR_TOKEN'
```

### **Issue**: 403 Forbidden
**Solution**: Check private app has "crm.objects.deals.read" scope enabled

### **Issue**: 429 Rate Limited
**Solution**: Implement retry with exponential backoff
```python
import time
import random

def retry_with_backoff(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return func()
        except RateLimitError as e:
            if attempt == max_retries - 1:
                raise
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            time.sleep(wait_time)
```

### **Issue**: Empty Deal List
**Solution**: Check if deals exist in the HubSpot portal and verify permissions

### **Issue**: Missing Properties in Response
**Solution**: Ensure properties are specified in the `properties` query parameter

---

## 💡 **Implementation Recommendations**

### 🎯 **Phase 1: Start Simple (Recommended)**
1. Implement only `/crm/v3/objects/deals`
2. Extract basic deal data (id, dealname, amount, dealstage, pipeline)
3. This covers 90% of deal analytics needs

### 🔧 **Phase 2: Add Advanced Features (If Needed)**
1. Add `/crm/v3/objects/deals/{dealId}` for detailed deal info
2. Add `/crm/v3/objects/deals/batch/read` for batch processing  
3. Add `/crm/v3/pipelines/deals` for pipeline metadata

### ⚡ **Performance Tip**
- **Simple approach**: 1 API call per 100 deals
- **Advanced approach**: 1 + N API calls (N = number of deals for details)
- Start simple to minimize API usage and complexity!

---

## 📞 Support Resources

- **HubSpot API Documentation**: https://developers.hubspot.com/docs/api/crm/deals
- **Rate Limiting Guide**: https://developers.hubspot.com/docs/api/usage-details
- **Authentication Guide**: https://developers.hubspot.com/docs/api/private-apps
- **Deal Properties Reference**: https://developers.hubspot.com/docs/api/crm/properties