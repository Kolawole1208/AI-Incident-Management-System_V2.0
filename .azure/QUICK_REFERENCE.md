# Webhook Setup Quick Reference

## Common Commands

### Test Webhooks

```bash
# Test from .env file (easiest)
python .azure/test_webhooks.py --from-env

# Test specific URLs
python .azure/test_webhooks.py \
  --logic-app-url "https://prod-xx.logic.azure.com:443/..." \
  --fabric-url "https://adf.azure.com/..."

# Test only Logic Apps
python .azure/test_webhooks.py --logic-app-url "https://prod-xx..."

# Test only Fabric Pipeline
python .azure/test_webhooks.py --fabric-url "https://adf..."
```

### Deploy Infrastructure

```bash
# Automated Bicep deployment
bash .azure/deploy-webhooks.sh

# Or use Azure CLI directly
az deployment group create \
  --resource-group my-rg \
  --template-file .azure/webhooks.bicep \
  --parameters location=eastus environment=dev
```

### Start Backend Server

```bash
# Install dependencies (first time only)
pip install -r backend/requirements.txt

# Start backend
cd backend
python -m uvicorn app.main:app --reload

# Server will be at http://localhost:8000
```

### Test Backend Integration

```bash
# Create incident
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "description": "Testing webhook integration",
    "severity": 1
  }'

# Analyze incident (triggers webhooks)
curl -X POST http://localhost:8000/api/incidents/1/analyze \
  -H "Content-Type: application/json"
```

## File Locations

| File | Purpose | Location |
|------|---------|----------|
| Setup Guide | Step-by-step instructions | `.azure/AZURE_WEBHOOKS_SETUP.md` |
| Testing Guide | How to test webhooks | `.azure/WEBHOOK_TESTING_GUIDE.md` |
| Checklist | Track progress | `.azure/WEBHOOK_INTEGRATION_CHECKLIST.md` |
| Test Script | Python test tool | `.azure/test_webhooks.py` |
| Bicep Template | Infrastructure code | `.azure/webhooks.bicep` |
| Deploy Script | Automated deployment | `.azure/deploy-webhooks.sh` |
| Configuration | Webhook URLs | `backend/.env` |
| Agent Service | Webhook integration | `backend/app/services/agent_service.py` |

## What Each File Does

### `.azure/test_webhooks.py`
- Python script to test webhook endpoints
- Sends test payloads to Logic Apps and Data Factory
- Reports success/failure with helpful error messages
- Usage: `python .azure/test_webhooks.py --from-env`

### `.azure/deploy-webhooks.sh`
- Bash script to deploy infrastructure automatically
- Creates Logic Apps, Data Factory, Storage Account
- Handles resource group and naming
- Requires: Azure CLI, authenticated session
- Usage: `bash .azure/deploy-webhooks.sh`

### `.azure/webhooks.bicep`
- Infrastructure as Code (IaC) template
- Defines Logic Apps workflow and Data Factory pipeline
- Can be deployed via Azure CLI or Portal
- Can be customized for your needs

### `backend/.env`
- Configuration file with webhook URLs
- Stores `LOGIC_APP_TRIGGER_URL` and `FABRIC_PIPELINE_TRIGGER_URL`
- Not committed to git for security
- Must be manually updated with actual URLs

### `backend/app/services/agent_service.py`
- Core service that calls the webhooks
- Methods: `trigger_alert()`, `trigger_fix()`
- Logs webhook status on startup
- Improved error handling and timeouts

## Setup Process (5 Steps)

### Step 1: Set Up Azure Resources

**Option A - Automatic (Recommended)**
```bash
bash .azure/deploy-webhooks.sh
# Follow prompts
```

**Option B - Manual**
1. Follow instructions in `.azure/AZURE_WEBHOOKS_SETUP.md`
2. Create Logic Apps in Azure Portal
3. Create Data Factory pipeline in Azure Portal

### Step 2: Get Webhook URLs

1. Go to Azure Portal
2. Navigate to Logic Apps resource
3. Open workflow, click HTTP trigger
4. Copy "HTTP POST URL"
5. Repeat for Data Factory webhook URL

### Step 3: Update Configuration

```bash
# Edit backend/.env
nano backend/.env

# Add URLs:
# LOGIC_APP_TRIGGER_URL=https://prod-xx.logic.azure.com/...&code=xxxxx
# FABRIC_PIPELINE_TRIGGER_URL=https://adf.azure.com/...
```

### Step 4: Test Webhooks

```bash
python .azure/test_webhooks.py --from-env

# Expected output:
# ✓ Logic Apps webhook is working!
# ✓ Fabric pipeline webhook is working!
```

### Step 5: Verify Integration

```bash
# Start backend
cd backend && python -m uvicorn app.main:app --reload

# Create test incident and verify webhooks are called
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "description": "Test", "severity": 1}'
```

## URL Format Reference

### Logic Apps URL Example
```
https://prod-12.logic.azure.com:443/workflows/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx/triggers/manual/paths/invoke?api-version=2016-06-01&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Format Notes:**
- Starts with `https://prod-` or similar
- Contains workflow ID (UUID)
- Ends with `&code=` or `&sig=` parameter
- Not a simple URL, must be complete with query parameters

### Data Factory Webhook URL Example
```
https://adfstudio.azure.com/api/integrationRuntimes/{runtimeName}/webhooks?code=xxxxxxxxxxxxx
```

**Format Notes:**
- May vary by Fabric/Data Factory version
- Contains integration runtime name
- Usually has `code` parameter for authentication

## Troubleshooting Quick Links

| Problem | Solution |
|---------|----------|
| "Connection refused" | Check URL is correct, Logic Apps is deployed |
| "401 Unauthorized" | Verify URL includes signature/code parameter |
| "404 Not Found" | Confirm webhook/trigger exists in Azure Portal |
| "Timeout" | Check internet connection, try again |
| "✗ URL not provided" | Update `.env` with actual webhook URLs |
| Backend won't start | Check Python dependencies: `pip install -r requirements.txt` |
| No email received | Check Logic Apps email action is configured |
| No audit log entry | Check Table Storage is created and writable |

## Architecture Overview

```
Incident Created
    ↓
Agent Analyzes
    ├─→ Calls trigger_alert() 
    │        ↓
    │   HTTP POST to Logic Apps
    │        ↓
    │   Logic Apps sends email
    │   & logs to Table Storage
    │
    └─→ Calls trigger_fix()
             ↓
        HTTP POST to Data Factory
             ↓
        Data Factory runs pipeline
        & logs to Table Storage
```

## Next Steps

1. **Follow Setup Guide**: Read `.azure/AZURE_WEBHOOKS_SETUP.md` for detailed instructions
2. **Deploy Infrastructure**: Run `bash .azure/deploy-webhooks.sh` to create Azure resources
3. **Get Webhook URLs**: Copy URLs from Azure Portal
4. **Update Configuration**: Add URLs to `backend/.env`
5. **Test Webhooks**: Run `python .azure/test_webhooks.py --from-env`
6. **Verify Integration**: Start backend and test end-to-end

## Support Resources

- **Setup Issues**: See `.azure/AZURE_WEBHOOKS_SETUP.md` Part 5 (Troubleshooting)
- **Testing Issues**: See `.azure/WEBHOOK_TESTING_GUIDE.md` 
- **Progress Tracking**: Use `.azure/WEBHOOK_INTEGRATION_CHECKLIST.md`
- **Azure Documentation**: https://docs.microsoft.com/azure/

## Command Cheat Sheet

```bash
# Navigate to project
cd "path/to/incident-ai-system"

# Install dependencies (first time only)
pip install -r requirements.txt

# Test webhooks
python .azure/test_webhooks.py --from-env

# Deploy infrastructure
bash .azure/deploy-webhooks.sh

# Start backend
cd backend && python -m uvicorn app.main:app --reload

# Create test incident
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","description":"Test","severity":1}'

# Analyze incident (triggers webhooks)
curl -X POST http://localhost:8000/api/incidents/1/analyze \
  -H "Content-Type: application/json"
```

---

**Remember**: Webhook URLs go in `backend/.env`, not in code!
