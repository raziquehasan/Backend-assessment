# HubSpot Deals ETL Service - API Documentation

## 📋 Table of Contents
1. [Overview](#overview)
2. [Authentication](#authentication)
3. [Base URLs](#base-urls)
4. [Common Response Formats](#common-response-formats)
5. [API Endpoints](#api-endpoints)
6. [Request & Response Schemas](#request--response-schemas)
7. [Error Handling](#error-handling)
8. [Examples](#examples)
9. [Rate Limiting](#rate-limiting)
10. [Changelog](#changelog)

---

## 🔍 Overview

The HubSpot Deals ETL Service provides a RESTful API for extracting, managing, and retrieving deal data from HubSpot CRM.

### API Version
- **Version**: `v1`
- **Base Path**: `/api/v1`
- **Content Type**: `application/json`
- **Documentation**: Available at `/docs` (Swagger UI)

### Key Features
- **Asynchronous Extraction**: Start long-running deal extraction jobs
- **Progress Tracking**: Monitor extraction status in real-time
- **Result Retrieval**: Fetch extracted deal data with pagination
- **Job Management**: Cancel or remove extraction jobs
- **Multi-tenant Support**: Isolated data per tenant

---

## 🔐 Authentication

### Authentication Method
The API uses **Bearer Token Authentication** with API keys.

```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
```

### Obtaining an API Key
1. Contact your system administrator
2. Generate an API key from the admin dashboard
3. Store the API key securely (never commit to version control)

### Required Headers
```http
Authorization: Bearer your_api_key_here
Content-Type: application/json
X-Tenant-ID: your_tenant_id (optional, for multi-tenant deployments)
```

### Authentication Errors
```json
{
  "status": "error",
  "error_code": "UNAUTHORIZED",
  "message": "Invalid or missing API key",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

---

## 🌐 Base URLs

### Development
```
http://localhost:8000/api/v1
```

### Staging
```
https://staging-api.hubspot-etl.example.com/api/v1
```

### Production
```
https://api.hubspot-etl.example.com/api/v1
```

### Swagger Documentation
```
http://localhost:8000/docs
http://localhost:8000/redoc
```

---

## 📊 Common Response Formats

### Success Response
```json
{
  "status": "success",
  "data": {},
  "message": "Operation completed successfully",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

### Error Response
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Invalid request parameters",
  "errors": {
    "field_name": "Error description"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

### Pagination Response
```json
{
  "pagination": {
    "current_page": 1,
    "page_size": 100,
    "total_items": 1500,
    "total_pages": 15,
    "has_next": true,
    "has_previous": false,
    "next_page": 2,
    "previous_page": null
  }
}
```

---

## 🔍 API Endpoints

### Endpoint Summary

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/scan/start` | Start a new deal extraction | ✅ Yes |
| GET | `/api/v1/scan/status/{scan_id}` | Get extraction status | ✅ Yes |
| GET | `/api/v1/scan/result/{scan_id}` | Get extraction results | ✅ Yes |
| POST | `/api/v1/scan/cancel/{scan_id}` | Cancel ongoing extraction | ✅ Yes |
| DELETE | `/api/v1/scan/remove/{scan_id}` | Remove extraction and data | ✅ Yes |
| GET | `/api/v1/health` | Service health check | ❌ No |

---

## 📡 API Endpoints - Detailed Documentation

### 1. Start Extraction

**POST** `/api/v1/scan/start`

Initiates a new HubSpot deals extraction process.

#### Request Headers
```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
X-Tenant-ID: <TENANT_ID> (optional)
```

#### Request Body Schema
```json
{
  "config": {
    "scanId": "string (required, 3-255 chars, alphanumeric with hyphens/underscores)",
    "tenantId": "string (optional, tenant identifier)",
    "hubspot": {
      "accessToken": "string (required, HubSpot Private App Access Token)",
      "properties": ["array of strings (optional, deal properties to extract)"],
      "archived": "boolean (optional, include archived deals, default: false)"
    },
    "extraction": {
      "batchSize": "integer (optional, 1-100, default: 100)",
      "maxRetries": "integer (optional, 1-10, default: 3)",
      "filters": {
        "pipelines": ["array of strings (optional, filter by pipelines)"],
        "stages": ["array of strings (optional, filter by stages)"],
        "dateRange": {
          "startDate": "string (optional, ISO 8601 date)",
          "endDate": "string (optional, ISO 8601 date)"
        }
      }
    }
  }
}
```

#### Request Body Example
```json
{
  "config": {
    "scanId": "hubspot-deals-2024-01",
    "tenantId": "tenant-123",
    "hubspot": {
      "accessToken": "pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "properties": [
        "dealname",
        "amount",
        "dealstage",
        "pipeline",
        "closedate",
        "createdate",
        "hs_lastmodifieddate"
      ],
      "archived": false
    },
    "extraction": {
      "batchSize": 100,
      "maxRetries": 3,
      "filters": {
        "pipelines": ["default"],
        "stages": ["closedwon", "qualifiedtobuy"]
      }
    }
  }
}
```

#### Response - Success (202 Accepted)
```json
{
  "status": "success",
  "message": "Deal extraction started successfully",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "pending",
    "createdAt": "2024-01-09T22:34:56Z"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Response - Error (400 Bad Request)
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Invalid request parameters",
  "errors": {
    "config.scanId": "Scan ID is required and must be 3-255 characters",
    "config.hubspot.accessToken": "HubSpot access token is required"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Response - Error (409 Conflict)
```json
{
  "status": "error",
  "error_code": "SCAN_ALREADY_EXISTS",
  "message": "A scan with this ID already exists and is currently running",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "existingStatus": "running"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Status Codes
- **202 Accepted**: Extraction started successfully
- **400 Bad Request**: Invalid request parameters
- **401 Unauthorized**: Missing or invalid authentication
- **409 Conflict**: Scan ID already exists
- **500 Internal Server Error**: Server error

---

### 2. Get Extraction Status

**GET** `/api/v1/scan/status/{scan_id}`

Retrieves the current status and progress of an extraction job.

#### Path Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `scan_id` | string | Yes | Unique scan identifier |

#### Request Headers
```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
X-Tenant-ID: <TENANT_ID> (optional)
```

#### Request Example
```http
GET /api/v1/scan/status/hubspot-deals-2024-01 HTTP/1.1
Host: api.hubspot-etl.example.com
Authorization: Bearer your_api_key_here
Content-Type: application/json
```

#### Response - Success (200 OK) - Running
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "running",
    "progress": {
      "totalDeals": 1500,
      "processedDeals": 750,
      "failedDeals": 5,
      "percentComplete": 50.0,
      "currentBatch": 8,
      "totalBatches": 15,
      "estimatedTimeRemaining": "00:05:30"
    },
    "startedAt": "2024-01-09T22:30:00Z",
    "completedAt": null,
    "errorMessage": null,
    "createdAt": "2024-01-09T22:29:45Z",
    "updatedAt": "2024-01-09T22:34:56Z"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Response - Success (200 OK) - Completed
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "completed",
    "progress": {
      "totalDeals": 1500,
      "processedDeals": 1495,
      "failedDeals": 5,
      "percentComplete": 100.0,
      "successRate": 99.67
    },
    "startedAt": "2024-01-09T22:30:00Z",
    "completedAt": "2024-01-09T22:45:30Z",
    "duration": "00:15:30",
    "errorMessage": null,
    "createdAt": "2024-01-09T22:29:45Z",
    "updatedAt": "2024-01-09T22:45:30Z"
  },
  "timestamp": "2024-01-09T22:50:00Z"
}
```

#### Response - Success (200 OK) - Failed
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "failed",
    "progress": {
      "totalDeals": 1500,
      "processedDeals": 250,
      "failedDeals": 250,
      "percentComplete": 16.67
    },
    "startedAt": "2024-01-09T22:30:00Z",
    "completedAt": "2024-01-09T22:35:00Z",
    "errorMessage": "HubSpot API authentication failed: Invalid access token",
    "errorCode": "HUBSPOT_AUTH_ERROR",
    "createdAt": "2024-01-09T22:29:45Z",
    "updatedAt": "2024-01-09T22:35:00Z"
  },
  "timestamp": "2024-01-09T22:50:00Z"
}
```

#### Response - Not Found (404)
```json
{
  "status": "error",
  "error_code": "SCAN_NOT_FOUND",
  "message": "Scan with ID 'hubspot-deals-2024-01' not found",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Status Values
- **pending**: Extraction queued but not started
- **running**: Extraction in progress
- **completed**: Extraction finished successfully
- **failed**: Extraction failed with error
- **cancelled**: Extraction cancelled by user

#### Status Codes
- **200 OK**: Status retrieved successfully
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Scan not found
- **500 Internal Server Error**: Server error

---

### 3. Get Extraction Results

**GET** `/api/v1/scan/result/{scan_id}`

Retrieves paginated extraction results with deal data.

#### Path Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `scan_id` | string | Yes | Unique scan identifier |

#### Query Parameters
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `page` | integer | No | 1 | Page number (minimum: 1) |
| `page_size` | integer | No | 100 | Items per page (1-1000) |
| `sort_by` | string | No | created_at | Sort field (created_at, amount, deal_name) |
| `sort_order` | string | No | desc | Sort order (asc, desc) |
| `filters` | object | No | {} | Filter criteria (stage, pipeline, etc.) |

#### Request Headers
```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
X-Tenant-ID: <TENANT_ID> (optional)
```

#### Request Example
```http
GET /api/v1/scan/result/hubspot-deals-2024-01?page=1&page_size=100&sort_by=amount&sort_order=desc HTTP/1.1
Host: api.hubspot-etl.example.com
Authorization: Bearer your_api_key_here
Content-Type: application/json
```

#### Response - Success (200 OK)
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "scanStatus": "completed",
    "deals": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "dealId": "12345678901",
        "dealName": "Enterprise Software License",
        "amount": 50000.00,
        "stage": "closedwon",
        "pipeline": "default",
        "closeDate": "2024-03-15T00:00:00Z",
        "createdAt": "2024-01-10T14:30:00Z",
        "updatedAt": "2024-03-15T10:25:30Z",
        "archived": false,
        "metadata": {
          "extractedAt": "2024-01-09T22:45:30Z",
          "scanId": "hubspot-deals-2024-01",
          "tenantId": "tenant-123"
        }
      },
      {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "dealId": "12345678902",
        "dealName": "Consulting Services Q1",
        "amount": 25000.00,
        "stage": "qualifiedtobuy",
        "pipeline": "default",
        "closeDate": null,
        "createdAt": "2024-02-05T09:15:00Z",
        "updatedAt": "2024-02-20T16:45:00Z",
        "archived": false,
        "metadata": {
          "extractedAt": "2024-01-09T22:45:30Z",
          "scanId": "hubspot-deals-2024-01",
          "tenantId": "tenant-123"
        }
      }
    ],
    "pagination": {
      "currentPage": 1,
      "pageSize": 100,
      "totalItems": 1495,
      "totalPages": 15,
      "hasNext": true,
      "hasPrevious": false,
      "nextPage": 2,
      "previousPage": null
    },
    "summary": {
      "totalDeals": 1495,
      "totalValue": 12500000.00,
      "averageValue": 8361.20,
      "byStage": {
        "closedwon": 450,
        "qualifiedtobuy": 320,
        "presentationscheduled": 280,
        "decisionmakerboughtin": 245,
        "appointmentscheduled": 200
      },
      "byPipeline": {
        "default": 1495
      }
    }
  },
  "timestamp": "2024-01-09T22:50:00Z"
}
```

#### Response - Error (404 Not Found)
```json
{
  "status": "error",
  "error_code": "SCAN_NOT_FOUND",
  "message": "Scan with ID 'hubspot-deals-2024-01' not found",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Response - Error (400 Bad Request)
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Invalid query parameters",
  "errors": {
    "page": "Page must be a positive integer",
    "page_size": "Page size must be between 1 and 1000"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Status Codes
- **200 OK**: Results retrieved successfully
- **400 Bad Request**: Invalid query parameters
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Scan not found
- **500 Internal Server Error**: Server error

---

### 4. Cancel Extraction

**POST** `/api/v1/scan/cancel/{scan_id}`

Cancels an ongoing extraction process.

#### Path Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `scan_id` | string | Yes | Unique scan identifier |

#### Request Headers
```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
X-Tenant-ID: <TENANT_ID> (optional)
```

#### Request Body (Optional)
```json
{
  "reason": "string (optional, cancellation reason)"
}
```

#### Request Example
```http
POST /api/v1/scan/cancel/hubspot-deals-2024-01 HTTP/1.1
Host: api.hubspot-etl.example.com
Authorization: Bearer your_api_key_here
Content-Type: application/json

{
  "reason": "User requested cancellation"
}
```

#### Response - Success (200 OK)
```json
{
  "status": "success",
  "message": "Extraction cancelled successfully",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "previousStatus": "running",
    "currentStatus": "cancelled",
    "progress": {
      "totalDeals": 1500,
      "processedDeals": 750,
      "failedDeals": 5,
      "percentComplete": 50.0
    },
    "cancelledAt": "2024-01-09T22:40:00Z",
    "cancelledBy": "user@example.com",
    "reason": "User requested cancellation"
  },
  "timestamp": "2024-01-09T22:40:00Z"
}
```

#### Response - Error (400 Bad Request)
```json
{
  "status": "error",
  "error_code": "INVALID_OPERATION",
  "message": "Cannot cancel extraction: scan is already completed",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "currentStatus": "completed"
  },
  "timestamp": "2024-01-09T22:40:00Z"
}
```

#### Response - Error (404 Not Found)
```json
{
  "status": "error",
  "error_code": "SCAN_NOT_FOUND",
  "message": "Scan with ID 'hubspot-deals-2024-01' not found",
  "timestamp": "2024-01-09T22:40:00Z"
}
```

#### Status Codes
- **200 OK**: Extraction cancelled successfully
- **400 Bad Request**: Cannot cancel (already completed/failed/cancelled)
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Scan not found
- **500 Internal Server Error**: Server error

---

### 5. Remove Extraction

**DELETE** `/api/v1/scan/remove/{scan_id}`

Removes an extraction job and all associated deal data.

#### Path Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `scan_id` | string | Yes | Unique scan identifier |

#### Request Headers
```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
X-Tenant-ID: <TENANT_ID> (optional)
```

#### Query Parameters
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `force` | boolean | No | false | Force delete even if running |

#### Request Example
```http
DELETE /api/v1/scan/remove/hubspot-deals-2024-01?force=false HTTP/1.1
Host: api.hubspot-etl.example.com
Authorization: Bearer your_api_key_here
Content-Type: application/json
```

#### Response - Success (200 OK)
```json
{
  "status": "success",
  "message": "Extraction and all associated data removed successfully",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "dealsRemoved": 1495,
    "status": "removed",
    "removedAt": "2024-01-09T23:00:00Z"
  },
  "timestamp": "2024-01-09T23:00:00Z"
}
```

#### Response - Error (400 Bad Request)
```json
{
  "status": "error",
  "error_code": "INVALID_OPERATION",
  "message": "Cannot remove extraction: scan is currently running. Use force=true to force deletion.",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "currentStatus": "running"
  },
  "timestamp": "2024-01-09T23:00:00Z"
}
```

#### Response - Error (404 Not Found)
```json
{
  "status": "error",
  "error_code": "SCAN_NOT_FOUND",
  "message": "Scan with ID 'hubspot-deals-2024-01' not found",
  "timestamp": "2024-01-09T23:00:00Z"
}
```

#### Status Codes
- **200 OK**: Extraction removed successfully
- **400 Bad Request**: Cannot remove (running without force flag)
- **401 Unauthorized**: Missing or invalid authentication
- **404 Not Found**: Scan not found
- **500 Internal Server Error**: Server error

---

## 📋 Request & Response Schemas

### ScanConfig Schema
```json
{
  "type": "object",
  "required": ["scanId", "hubspot"],
  "properties": {
    "scanId": {
      "type": "string",
      "minLength": 3,
      "maxLength": 255,
      "pattern": "^[a-zA-Z0-9-_]+$",
      "description": "Unique identifier for the scan"
    },
    "tenantId": {
      "type": "string",
      "description": "Tenant identifier for multi-tenant deployments"
    },
    "hubspot": {
      "type": "object",
      "required": ["accessToken"],
      "properties": {
        "accessToken": {
          "type": "string",
          "description": "HubSpot Private App Access Token"
        },
        "properties": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Deal properties to extract"
        },
        "archived": {
          "type": "boolean",
          "default": false,
          "description": "Include archived deals"
        }
      }
    },
    "extraction": {
      "type": "object",
      "properties": {
        "batchSize": {
          "type": "integer",
          "minimum": 1,
          "maximum": 100,
          "default": 100,
          "description": "Number of deals per batch"
        },
        "maxRetries": {
          "type": "integer",
          "minimum": 1,
          "maximum": 10,
          "default": 3,
          "description": "Maximum retry attempts"
        },
        "filters": {
          "type": "object",
          "properties": {
            "pipelines": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "stages": {
              "type": "array",
              "items": {
                "type": "string"
              }
            },
            "dateRange": {
              "type": "object",
              "properties": {
                "startDate": {
                  "type": "string",
                  "format": "date-time"
                },
                "endDate": {
                  "type": "string",
                  "format": "date-time"
                }
              }
            }
          }
        }
      }
    }
  }
}
```

### Deal Schema
```json
{
  "type": "object",
  "properties": {
    "id": {
      "type": "string",
      "format": "uuid",
      "description": "Internal record ID"
    },
    "dealId": {
      "type": "string",
      "description": "HubSpot deal ID"
    },
    "dealName": {
      "type": "string",
      "description": "Deal name"
    },
    "amount": {
      "type": "number",
      "format": "decimal",
      "description": "Deal value"
    },
    "stage": {
      "type": "string",
      "description": "Current deal stage"
    },
    "pipeline": {
      "type": "string",
      "description": "Pipeline identifier"
    },
    "closeDate": {
      "type": "string",
      "format": "date-time",
      "nullable": true,
      "description": "Expected or actual close date"
    },
    "createdAt": {
      "type": "string",
      "format": "date-time",
      "description": "Deal creation timestamp"
    },
    "updatedAt": {
      "type": "string",
      "format": "date-time",
      "description": "Last update timestamp"
    },
    "archived": {
      "type": "boolean",
      "description": "Archive status"
    },
    "metadata": {
      "type": "object",
      "properties": {
        "extractedAt": {
          "type": "string",
          "format": "date-time"
        },
        "scanId": {
          "type": "string"
        },
        "tenantId": {
          "type": "string"
        }
      }
    }
  }
}
```

---

## ⚠️ Error Handling

### Error Response Format
```json
{
  "status": "error",
  "error_code": "ERROR_CODE",
  "message": "Human-readable error message",
  "errors": {
    "field_name": "Field-specific error message"
  },
  "timestamp": "2024-01-09T22:34:56Z",
  "request_id": "req_123456789"
}
```

### Common Error Codes

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Request validation failed |
| `UNAUTHORIZED` | 401 | Missing or invalid authentication |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `SCAN_NOT_FOUND` | 404 | Scan not found |
| `SCAN_ALREADY_EXISTS` | 409 | Scan ID already exists |
| `INVALID_OPERATION` | 400 | Operation not allowed in current state |
| `HUBSPOT_AUTH_ERROR` | 401 | HubSpot authentication failed |
| `HUBSPOT_RATE_LIMIT` | 429 | HubSpot API rate limit exceeded |
| `INTERNAL_ERROR` | 500 | Internal server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

### Error Examples

#### Validation Error (400)
```json
{
  "status": "error",
  "error_code": "VALIDATION_ERROR",
  "message": "Request validation failed",
  "errors": {
    "config.scanId": "Scan ID must be 3-255 characters",
    "config.hubspot.accessToken": "Access token is required"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Authentication Error (401)
```json
{
  "status": "error",
  "error_code": "UNAUTHORIZED",
  "message": "Invalid or missing API key",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Not Found Error (404)
```json
{
  "status": "error",
  "error_code": "SCAN_NOT_FOUND",
  "message": "Scan with ID 'hubspot-deals-2024-01' not found",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Rate Limit Error (429)
```json
{
  "status": "error",
  "error_code": "HUBSPOT_RATE_LIMIT",
  "message": "HubSpot API rate limit exceeded. Please retry after 10 seconds.",
  "retry_after": 10,
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### Server Error (500)
```json
{
  "status": "error",
  "error_code": "INTERNAL_ERROR",
  "message": "An unexpected error occurred",
  "incident_id": "inc_123456789",
  "timestamp": "2024-01-09T22:34:56Z"
}
```

---

## 📚 Examples

### Complete Extraction Workflow

#### 1. Start Extraction
```bash
curl -X POST "https://api.hubspot-etl.example.com/api/v1/scan/start" \
  -H "Authorization: Bearer your_api_key_here" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: tenant-123" \
  -d '{
    "config": {
      "scanId": "hubspot-deals-2024-01",
      "tenantId": "tenant-123",
      "hubspot": {
        "accessToken": "pat-na1-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "properties": [
          "dealname",
          "amount",
          "dealstage",
          "pipeline",
          "closedate"
        ],
        "archived": false
      },
      "extraction": {
        "batchSize": 100,
        "maxRetries": 3
      }
    }
  }'
```

**Response:**
```json
{
  "status": "success",
  "message": "Deal extraction started successfully",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "status": "pending",
    "createdAt": "2024-01-09T22:34:56Z"
  },
  "timestamp": "2024-01-09T22:34:56Z"
}
```

#### 2. Check Status
```bash
curl -X GET "https://api.hubspot-etl.example.com/api/v1/scan/status/hubspot-deals-2024-01" \
  -H "Authorization: Bearer your_api_key_here" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: tenant-123"
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "status": "running",
    "progress": {
      "totalDeals": 1500,
      "processedDeals": 750,
      "percentComplete": 50.0
    },
    "startedAt": "2024-01-09T22:30:00Z"
  },
  "timestamp": "2024-01-09T22:35:00Z"
}
```

#### 3. Fetch Results
```bash
curl -X GET "https://api.hubspot-etl.example.com/api/v1/scan/result/hubspot-deals-2024-01?page=1&page_size=100" \
  -H "Authorization: Bearer your_api_key_here" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: tenant-123"
```

**Response:**
```json
{
  "status": "success",
  "data": {
    "scanId": "hubspot-deals-2024-01",
    "deals": [
      {
        "dealId": "12345678901",
        "dealName": "Enterprise Software License",
        "amount": 50000.00,
        "stage": "closedwon",
        "pipeline": "default"
      }
    ],
    "pagination": {
      "currentPage": 1,
      "pageSize": 100,
      "totalItems": 1495,
      "totalPages": 15
    }
  },
  "timestamp": "2024-01-09T22:50:00Z"
}
```

#### 4. Cancel Extraction (if needed)
```bash
curl -X POST "https://api.hubspot-etl.example.com/api/v1/scan/cancel/hubspot-deals-2024-01" \
  -H "Authorization: Bearer your_api_key_here" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: tenant-123" \
  -d '{
    "reason": "User requested cancellation"
  }'
```

#### 5. Remove Extraction (cleanup)
```bash
curl -X DELETE "https://api.hubspot-etl.example.com/api/v1/scan/remove/hubspot-deals-2024-01" \
  -H "Authorization: Bearer your_api_key_here" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: tenant-123"
```

### Python Examples

#### Start Extraction
```python
import requests

url = "https://api.hubspot-etl.example.com/api/v1/scan/start"
headers = {
    "Authorization": "Bearer your_api_key_here",
    "Content-Type": "application/json",
    "X-Tenant-ID": "tenant-123"
}
payload = {
    "config": {
        "scanId": "hubspot-deals-2024-01",
        "tenantId": "tenant-123",
        "hubspot": {
            "accessToken": "pat-na1-xxxxxxxx",
            "properties": ["dealname", "amount", "dealstage", "pipeline"],
            "archived": False
        },
        "extraction": {
            "batchSize": 100,
            "maxRetries": 3
        }
    }
}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

#### Monitor Progress
```python
import requests
import time

scan_id = "hubspot-deals-2024-01"
url = f"https://api.hubspot-etl.example.com/api/v1/scan/status/{scan_id}"
headers = {
    "Authorization": "Bearer your_api_key_here",
    "Content-Type": "application/json",
    "X-Tenant-ID": "tenant-123"
}

while True:
    response = requests.get(url, headers=headers)
    data = response.json()
    
    status = data["data"]["status"]
    progress = data["data"].get("progress", {})
    
    print(f"Status: {status}")
    if progress:
        print(f"Progress: {progress.get('percentComplete', 0)}%")
    
    if status in ["completed", "failed", "cancelled"]:
        break
    
    time.sleep(10)  # Check every 10 seconds
```

#### Fetch Paginated Results
```python
import requests

scan_id = "hubspot-deals-2024-01"
page = 1
all_deals = []

headers = {
    "Authorization": "Bearer your_api_key_here",
    "Content-Type": "application/json",
    "X-Tenant-ID": "tenant-123"
}

while True:
    url = f"https://api.hubspot-etl.example.com/api/v1/scan/result/{scan_id}"
    params = {"page": page, "page_size": 100}
    
    response = requests.get(url, headers=headers, params=params)
    data = response.json()
    
    if response.status_code == 200:
        deals = data["data"]["deals"]
        all_deals.extend(deals)
        
        pagination = data["data"]["pagination"]
        if not pagination["hasNext"]:
            break
        
        page += 1
    else:
        print(f"Error: {response.status_code}")
        break

print(f"Total deals retrieved: {len(all_deals)}")
```

---

## ⚡ Rate Limiting

### Rate Limits
- **Standard Tier**: 100 requests per minute per API key
- **Premium Tier**: 1000 requests per minute per API key

### Rate Limit Headers
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1704835200
```

### Rate Limit Exceeded Response
```json
{
  "status": "error",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "message": "API rate limit exceeded. Please retry after 60 seconds.",
  "retry_after": 60,
  "timestamp": "2024-01-09T22:34:56Z"
}
```

### Best Practices
- Implement exponential backoff on rate limit errors
- Cache results when possible
- Use pagination efficiently
- Monitor rate limit headers

---

## 📝 Changelog

### Version 1.0.0 (2024-01-09)
- Initial API release
- Added scan management endpoints
- Added result retrieval with pagination
- Added multi-tenant support
- Added comprehensive error handling

---

## 📞 Support

For API support and questions:
- **Documentation**: `/docs` (Swagger UI)
- **Email**: api-support@example.com
- **GitHub Issues**: [Create an issue](https://github.com/your-repo/issues)

---

**API Version**: 1.0.0  
**Last Updated**: 2024-01-09  
**OpenAPI Specification**: Available at `/openapi.json`