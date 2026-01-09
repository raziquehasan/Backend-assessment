# 🎉 HubSpot Deals ETL Service - Setup Complete!

## ✅ Configuration Summary

Your HubSpot Deals ETL Service has been successfully configured with the following credentials:

### 🔑 HubSpot Credentials

**Private App**: DLT Deals Extractor  
**Access Token**: `your_private_app_token_here`  
**Developer API Key**: `your_developer_api_key_here`  
**Scope**: `crm.objects.deals.read`  
**Organization**: Maulana Azad College of Engineering and Technology

### 📁 Files Created

✅ `.env` - Environment configuration with your HubSpot credentials  
✅ `.env.example` - Template for environment variables  
✅ `.gitignore` - Prevents sensitive files from being committed  
✅ `verify_config.py` - Configuration verification script  

---

## 🚀 Next Steps

### 1. Set Up Database Password

Edit the `.env` file and add your PostgreSQL password:

```bash
# Open .env file
notepad .env

# Find this line and add your password:
DB_PASSWORD=your_postgres_password_here
```

### 2. Create Database

```bash
# Create PostgreSQL database
createdb hubspot_deals_db

# Or using psql:
psql -U postgres
CREATE DATABASE hubspot_deals_db;
\q
```

### 3. Install Python Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Or install individually:
pip install python-dotenv requests dlt psycopg2-binary
```

### 4. Verify Configuration

```bash
# Run the verification script
python verify_config.py
```

Expected output:
```
✅ HUBSPOT_API_TOKEN: your_private_app_token_here
✅ HUBSPOT_BASE_URL: https://api.hubapi.com
✅ PIPELINE_NAME: hubspot_deals_pipeline
✅ DATABASE_SCHEMA: hubspot_deals
✅ Successfully connected to HubSpot API
✅ Configuration is valid!
```

### 5. Create Test Data in HubSpot

Follow the **Test Data Setup** guide in `docs/README.md` to create 5 test deals:

1. Enterprise CRM Implementation - $5,000 (Qualified to Buy)
2. Marketing Automation Platform - $25,000 (Presentation Scheduled)
3. Sales Analytics Dashboard - $50,000 (Closed Won)
4. Customer Support Portal - $75,000 (Closed Lost)
5. Enterprise Data Warehouse - $100,000 (Decision Maker Bought In)

### 6. Run Your First Extraction

```bash
# Start the ETL service
python -m hubspot_user.main

# Or using the API:
curl -X POST "http://localhost:8000/api/v1/scan/start" \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "scanId": "test-extraction-001",
      "tenantId": "maulana-azad-college",
      "hubspot": {
        "accessToken": "your_private_app_token_here",
        "properties": ["dealname", "amount", "dealstage", "pipeline"],
        "archived": false
      }
    }
  }'
```

---

## 📊 Quick Reference

### Environment Variables

| Variable | Value | Description |
|----------|-------|-------------|
| `HUBSPOT_API_TOKEN` | `your_private_app_token_here` | Private App Access Token |
| `HUBSPOT_BASE_URL` | `https://api.hubapi.com` | HubSpot API Base URL |
| `PIPELINE_NAME` | `hubspot_deals_pipeline` | DLT Pipeline Name |
| `DATABASE_SCHEMA` | `hubspot_deals` | PostgreSQL Schema |
| `TENANT_ID` | `maulana-azad-college` | Organization ID |

### API Endpoints

- **Start Extraction**: `POST /api/v1/scan/start`
- **Get Status**: `GET /api/v1/scan/status/{scan_id}`
- **Get Results**: `GET /api/v1/scan/result/{scan_id}`
- **Cancel Scan**: `POST /api/v1/scan/cancel/{scan_id}`
- **Remove Scan**: `DELETE /api/v1/scan/remove/{scan_id}`

### Database Tables

- `scan_jobs` - Tracks extraction jobs
- `hubspot_deals` - Stores extracted deal data

---

## 🔒 Security Reminders

✅ **Never commit `.env` file** - It's already in `.gitignore`  
✅ **Rotate tokens every 90 days** - Set a calendar reminder  
✅ **Monitor API usage** - Check HubSpot dashboard regularly  
✅ **Use different tokens** - Dev, staging, and production  
✅ **Keep tokens secure** - Don't share in Slack, email, or screenshots  

---

## 🧪 Testing Your Setup

### Test 1: Verify API Connection

```bash
curl --request GET \
  --url 'https://api.hubapi.com/crm/v3/objects/deals?limit=1' \
  --header 'Authorization: Bearer your_private_app_token_here' \
  --header 'Content-Type: application/json'
```

### Test 2: Check Database Connection

```bash
psql -U postgres -d hubspot_deals_db -c "SELECT version();"
```

### Test 3: Verify Python Configuration

```bash
python -c "from hubspot_user.config import Config; print(Config.get_hubspot_config())"
```

---

## 📚 Documentation

- **README**: `docs/README.md` - Complete setup guide
- **API Docs**: `docs/APi-DOCS.md` - API endpoint reference
- **Database Schema**: `docs/DATABASE-DESIGN-DOCS.md` - Database design
- **Integration Guide**: `docs/INTEGRATION-DOCS.md` - HubSpot API details

---

## 🆘 Troubleshooting

### Issue: "HUBSPOT_API_TOKEN not set"
**Solution**: Make sure `.env` file exists and contains the token

### Issue: "401 Unauthorized"
**Solution**: Verify token is correct and hasn't been rotated

### Issue: "403 Forbidden"
**Solution**: Check app has `crm.objects.deals.read` scope enabled

### Issue: Database connection error
**Solution**: Set `DB_PASSWORD` in `.env` file

---

## 📞 Support

For issues or questions:
- Check documentation in `docs/` folder
- Review HubSpot API docs: https://developers.hubspot.com/docs/api/crm/deals
- Verify configuration with: `python verify_config.py`

---

**Setup Date**: 2024-01-09  
**Service Version**: 1.0.0  
**HubSpot API Version**: v3  

🎉 **You're all set! Happy data extracting!** 🎉
