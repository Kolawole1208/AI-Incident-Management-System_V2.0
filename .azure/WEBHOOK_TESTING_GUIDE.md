# Webhook Testing Guide

## Overview

This guide explains how to test the Azure Logic Apps and Data Factory webhooks to ensure they are properly configured and responding to requests from the incident management system.

## Prerequisites

- Python 3.8+
- `requests` library installed: `pip install requests`
- `.env` file populated with webhook URLs (optional, if using `--from-env` flag)

## Quick Start

### 1. Test with URLs as Arguments

```bash
# Test both webhooks
python .azure/test_webhooks.py \
  --logic-app-url "https://prod-xx.logic.azure.com:443/..." \
  --fabric-url "https://adf.azure.com/..."

# Test only Logic Apps
python .azure/test_webhooks.py --logic-app-url "https://prod-xx.logic.azure.com:443/..."

# Test only Fabric Pipeline
python .azure/test_webhooks.py --fabric-url "https://adf.azure.com/..."
```

### 2. Test Using Environment Variables from .env

```bash
# Install python-dotenv first
pip install python-dotenv

# Run with automatic URL loading from backend/.env
python .azure/test_webhooks.py --from-env
```

## What Gets Tested

### Logic Apps Webhook Test

The test sends the following payload to your Logic Apps trigger:

```json
{
  "message": "Test Alert - Database Connection Failed at 2024-01-15T10:30:45.123456",
  "type": "alert"
}
```

**Expected Response:**
- Status Code: `200` or `202` (Accepted)
- Logic Apps should process the alert and send an email notification

**Success Indicators:**
- ✓ Response status code is 200 or 202
- ✓ Email is received from the Logic Apps workflow
- ✓ Response body shows workflow execution details

### Fabric Pipeline Webhook Test

The test sends the following payload to your Data Factory webhook:

```json
{
  "incident_id": 1,
  "fix_description": "Test fix execution - Restart database service",
  "type": "fix",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

**Expected Response:**
- Status Code: `200`, `202`, or `204` (No Content)
- Data Factory should log the fix request to Table Storage

**Success Indicators:**
- ✓ Response status code is 200, 202, or 204
- ✓ Entry appears in Table Storage audit log
- ✓ Data Factory pipeline execution is triggered

## Output Examples

### Successful Logic Apps Test

```
============================================================
Testing Logic Apps Alert Webhook
============================================================

ℹ Webhook URL: https://prod-xx.logic.azure.com:443/...
ℹ Payload: {
  "message": "Test Alert - Database Connection Failed...",
  "type": "alert"
}
ℹ Sending request...
ℹ Response Status: 202
ℹ Response Body: {
  "id": "run123",
  "name": "Alert Processing",
  "status": "Running"
}
✓ Logic Apps webhook is working!
```

### Failed Logic Apps Test (Invalid URL)

```
============================================================
Testing Logic Apps Alert Webhook
============================================================

ℹ Webhook URL: https://invalid-url.com/...
ℹ Payload: {...}
ℹ Sending request...
✗ Connection error: Name or service not known
```

### Failed Logic Apps Test (Wrong URL)

```
============================================================
Testing Logic Apps Alert Webhook
============================================================

ℹ Response Status: 401
✗ Webhook returned unexpected status: 401
✗ Response: {"error":"Webhook signature verification failed"}
```

## Troubleshooting

### Connection Refused (Connection error)

**Cause:** URL is incorrect or Logic Apps webhook is not created

**Solution:**
1. Verify the webhook URL is correct in Azure Portal
2. Ensure Logic Apps is deployed and active
3. Check the URL copied from Logic Apps trigger

### Timeout (Request timed out)

**Cause:** Azure service is slow or network issue

**Solution:**
1. Verify your internet connection
2. Try the test again (cloud services can be temporarily slow)
3. Check Azure service status in portal

### 401 Unauthorized

**Cause:** Webhook signature verification failed

**Solution:**
1. Ensure you copied the complete URL including the signature/code parameter
2. The URL should end with `...&code=XXXXX` or similar
3. Try regenerating the webhook URL in Azure Portal

### 404 Not Found

**Cause:** Logic Apps workflow or endpoint doesn't exist

**Solution:**
1. Verify the Logic Apps resource exists in your resource group
2. Check that the HTTP trigger is enabled in the workflow
3. Verify the webhook URL is from the correct trigger

### 500 Server Error

**Cause:** Logic Apps workflow has an error

**Solution:**
1. Check the Logic Apps run history in Azure Portal
2. Look for errors in the workflow actions
3. Verify all actions (email, table storage) are properly configured

## Test Scenarios

### Scenario 1: Full Integration Test

1. Create an incident via the API:
```bash
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Database Connection Failed",
    "description": "Unable to connect to primary database",
    "severity": 2
  }'
```

2. Run webhook test:
```bash
python .azure/test_webhooks.py --from-env
```

3. Verify:
   - Both webhooks respond with 200/202/204
   - Email is received from Logic Apps
   - Audit log entry appears in Table Storage

### Scenario 2: Alert-Only Test

1. Run only Logic Apps test:
```bash
python .azure/test_webhooks.py --logic-app-url "your-url-here"
```

2. Verify email is received

### Scenario 3: Fix-Only Test

1. Run only Fabric test:
```bash
python .azure/test_webhooks.py --fabric-url "your-url-here"
```

2. Verify Table Storage entry is created

## Interpreting Response Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | OK | Webhook processed synchronously |
| 202 | Accepted | Webhook queued for async processing (expected for Logic Apps) |
| 204 | No Content | Webhook processed (expected for Data Factory 204 response) |
| 401 | Unauthorized | Check webhook URL signature/code |
| 404 | Not Found | Webhook endpoint doesn't exist |
| 500 | Server Error | Check Logic Apps/Data Factory logs |
| Timeout | No response | Check service status and network |

## Command Reference

### Basic Syntax

```bash
python .azure/test_webhooks.py [OPTIONS]
```

### Options

| Option | Description | Example |
|--------|-------------|---------|
| `--logic-app-url URL` | Logic Apps webhook URL | `--logic-app-url "https://prod-xx..."` |
| `--fabric-url URL` | Data Factory webhook URL | `--fabric-url "https://adf-xx..."` |
| `--from-env` | Load URLs from backend/.env | `--from-env` |
| `-h, --help` | Show help message | `--help` |

### Examples

```bash
# Test from .env file
python .azure/test_webhooks.py --from-env

# Test with explicit URLs
python .azure/test_webhooks.py \
  --logic-app-url "https://prod-xx.logic.azure.com/..." \
  --fabric-url "https://df.azure.com/..."

# Test only Logic Apps
python .azure/test_webhooks.py --logic-app-url "https://prod-xx.logic.azure.com/..."

# Show help
python .azure/test_webhooks.py --help
```

## Next Steps

1. After successfully testing both webhooks, update the agent service to use them
2. Configure the backend to automatically call webhooks on incident escalation
3. Monitor webhook execution in Azure Portal
4. Set up alerts for webhook failures

## Additional Resources

- [Azure Logic Apps Webhook Triggers](https://learn.microsoft.com/azure/logic-apps/logic-apps-workflow-triggering-webhooks)
- [Azure Data Factory Webhooks](https://learn.microsoft.com/azure/data-factory/how-to-create-pipelines)
- [Azure Table Storage Monitoring](https://learn.microsoft.com/azure/storage/common/storage-monitoring-diagnosing-troubleshooting)
