# Webhook Integration Checklist

This checklist helps you track the setup and testing of Azure webhook integrations for the incident management system.

## Phase 1: Prerequisites ✓

- [ ] Azure subscription with appropriate permissions
- [ ] Azure CLI installed and authenticated (`az login`)
- [ ] Python 3.8+ installed
- [ ] `requests` library installed (`pip install requests`)
- [ ] `python-dotenv` installed (`pip install python-dotenv`) - optional but recommended
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Docker and Docker Compose installed (for running the system)

## Phase 2: Azure Resource Deployment

### Option A: Automated Deployment (Recommended)

- [ ] Review `.azure/webhooks.bicep` template
- [ ] Run deployment script: `bash .azure/deploy-webhooks.sh`
- [ ] Provide required parameters when prompted:
  - [ ] Subscription ID
  - [ ] Resource group name
  - [ ] Region (e.g., `eastus`)
  - [ ] Environment name (e.g., `dev`, `prod`)
- [ ] Wait for deployment to complete (5-10 minutes)
- [ ] Verify deployment succeeded in Azure Portal

### Option B: Manual Azure Portal Setup

#### Logic Apps Workflow

- [ ] Create new Logic App in Azure Portal
- [ ] Open Logic Apps Designer
- [ ] Add HTTP trigger with POST method
- [ ] Configure trigger to accept incident alert JSON:
```json
{
  "message": "string",
  "type": "alert"
}
```
- [ ] Add email action to send notifications
- [ ] Add action to log to Table Storage (audit trail)
- [ ] Save workflow
- [ ] Copy webhook URL from trigger
- [ ] Save URL to `LOGIC_APP_TRIGGER_URL` in `.env`

#### Data Factory Pipeline (Fabric)

- [ ] Create new Data Factory resource in Azure Portal (or use existing)
- [ ] Create new pipeline
- [ ] Add webhook activity as trigger
- [ ] Configure pipeline to accept fix JSON:
```json
{
  "incident_id": "number",
  "fix_description": "string",
  "type": "fix",
  "timestamp": "ISO 8601 datetime"
}
```
- [ ] Add copy activity to log execution to Table Storage
- [ ] Publish pipeline
- [ ] Copy webhook URL from activity
- [ ] Save URL to `FABRIC_PIPELINE_TRIGGER_URL` in `.env`

## Phase 3: Configuration

### Environment Setup

- [ ] Open `backend/.env`
- [ ] Locate `LOGIC_APP_TRIGGER_URL` placeholder
- [ ] Replace with actual URL from Logic Apps trigger
  - [ ] Verify URL starts with `https://prod-`
  - [ ] Verify URL includes signature/code parameter (`&code=XXXXX`)
- [ ] Locate `FABRIC_PIPELINE_TRIGGER_URL` placeholder
- [ ] Replace with actual URL from Data Factory webhook
  - [ ] Verify URL is not empty
  - [ ] Verify format matches Data Factory requirements
- [ ] Save `.env` file
- [ ] Verify no placeholder text remains

### Verification

- [ ] Check that URLs in `.env` are not commented out
- [ ] Confirm `.env` file is readable by backend process
- [ ] Ensure `.env` is in `backend/` directory, not workspace root

## Phase 4: Testing

### Individual Component Tests

#### Test Logic Apps Webhook

```bash
cd incident-ai-system
python .azure/test_webhooks.py --logic-app-url "YOUR_LOGIC_APP_URL"
```

- [ ] Response status code is 200 or 202
- [ ] Test completes without timeout
- [ ] No authentication errors (401)
- [ ] No not-found errors (404)
- [ ] Check for email notification in inbox (may take 1-2 minutes)

#### Test Fabric Pipeline Webhook

```bash
python .azure/test_webhooks.py --fabric-url "YOUR_FABRIC_URL"
```

- [ ] Response status code is 200, 202, or 204
- [ ] Test completes without timeout
- [ ] No authentication errors (401)
- [ ] No not-found errors (404)
- [ ] Check Data Factory run history for execution

#### Test Using Environment Variables

```bash
python .azure/test_webhooks.py --from-env
```

- [ ] Both webhooks are loaded from `.env`
- [ ] Both tests complete successfully
- [ ] No "URL not provided" warnings

### Backend Integration Test

- [ ] Start backend server: `cd backend && python -m uvicorn app.main:app --reload`
- [ ] Check logs for webhook status on startup:
  ```
  ✓ Logic Apps webhook configured
  ✓ Fabric pipeline webhook configured
  ```
- [ ] Server starts without errors
- [ ] Server runs on http://localhost:8000

### API Integration Test

```bash
# Create test incident
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "description": "Testing webhook integration",
    "severity": 1
  }'

# Note the incident ID from response
# Then run agent analysis
curl -X POST http://localhost:8000/api/incidents/{INCIDENT_ID}/analyze \
  -H "Content-Type: application/json"
```

- [ ] Incident is created successfully
- [ ] Analysis endpoint executes without errors
- [ ] Backend logs show webhook calls:
  - [ ] "Triggering alert webhook:" message appears
  - [ ] "Triggering fix webhook:" message appears
- [ ] Response times are reasonable (< 35 seconds)

### End-to-End Verification

- [ ] Alert webhook triggered:
  - [ ] Email received in inbox from Logic Apps
  - [ ] Entry in Table Storage audit log
- [ ] Fix webhook triggered:
  - [ ] Pipeline execution appears in Data Factory run history
  - [ ] Entry in Table Storage for fix execution
- [ ] Agent service logs show success (✓) indicators

## Phase 5: Monitoring & Troubleshooting

### Logging Setup

- [ ] Backend logging enabled in `main.py`
- [ ] Check `backend/logs/` directory for webhook execution logs
- [ ] Verify application.log contains webhook calls

### Azure Portal Monitoring

#### Logic Apps

- [ ] Navigate to Logic Apps resource in Azure Portal
- [ ] View "Runs" tab to see webhook trigger executions
- [ ] Verify each run shows:
  - [ ] Green checkmark (successful execution)
  - [ ] Correct input payload
  - [ ] Email action completed
  - [ ] Table storage insert successful

#### Data Factory

- [ ] Navigate to Data Factory resource in Azure Portal
- [ ] View "Pipeline runs" to see webhook-triggered executions
- [ ] Verify each run shows:
  - [ ] Green checkmark (successful execution)
  - [ ] Correct input parameters
  - [ ] Activity (copy to Table Storage) completed
  - [ ] No failed activities

#### Table Storage

- [ ] Navigate to Storage Account in Azure Portal
- [ ] View "Tables"
- [ ] Check audit log table for entries:
  - [ ] `alerts` table contains alert records
  - [ ] `fixes` table contains fix execution records
  - [ ] Timestamps match webhook call times

### Troubleshooting

If Logic Apps webhook test fails:
- [ ] Verify URL is correct and complete (includes signature)
- [ ] Check Logic Apps is deployed and running in Azure Portal
- [ ] Try regenerating webhook URL
- [ ] Check Logic Apps run history for errors
- [ ] Verify HTTP trigger is enabled
- [ ] Test with `curl` command from documentation

If Fabric Pipeline webhook test fails:
- [ ] Verify URL format matches Data Factory requirements
- [ ] Check pipeline is published in Data Factory
- [ ] Verify webhook activity is enabled
- [ ] Check pipeline runs history for errors
- [ ] Ensure integration runtime is active
- [ ] Verify storage account has write permissions

If backend doesn't recognize webhooks:
- [ ] Verify `.env` file is saved with actual URLs
- [ ] Ensure `.env` is in `backend/` directory
- [ ] Restart backend server after updating `.env`
- [ ] Check for typos in environment variable names
- [ ] Verify URLs don't have extra whitespace

## Phase 6: Production Readiness

### Performance Testing

- [ ] Load test with multiple concurrent incidents
- [ ] Verify webhook response times stay under 35 seconds
- [ ] Monitor webhook timeouts and retries
- [ ] Check for webhook queue buildup

### Security Review

- [ ] Verify webhook URLs are not hardcoded in code
- [ ] Confirm URLs are only in `.env` (not in git history)
- [ ] Check webhook URLs have proper authentication (signature/code)
- [ ] Verify storage accounts have proper access controls
- [ ] Review Logic Apps permissions (least privilege)
- [ ] Review Data Factory service principal permissions

### Documentation

- [ ] Keep `.env` file documented with URL format
- [ ] Document webhook URL rotation procedure
- [ ] Create runbook for webhook troubleshooting
- [ ] Document expected email templates from Logic Apps
- [ ] Document Table Storage schema for audit logs

## Phase 7: Ongoing Maintenance

- [ ] Monitor webhook execution rates monthly
- [ ] Review webhook error logs for patterns
- [ ] Test webhook failover procedures
- [ ] Update URLs if Azure resources are recreated
- [ ] Archive old webhook logs periodically
- [ ] Review and optimize webhook payloads

---

## Status Summary

**Overall Progress: ___% Complete**

- [ ] Completed: ___ / 60 checklist items
- [ ] Blocked by: _________
- [ ] Notes: ________________

## Important Contacts & References

- Azure Support: https://support.microsoft.com/azure
- Logic Apps Documentation: https://docs.microsoft.com/azure/logic-apps/
- Data Factory Documentation: https://docs.microsoft.com/azure/data-factory/
- Webhook Testing Guide: `WEBHOOK_TESTING_GUIDE.md`
- Webhook Setup Guide: `AZURE_WEBHOOKS_SETUP.md`

---

**Last Updated:** [DATE]
**Updated By:** [USER]
**Status:** [IN PROGRESS / BLOCKED / COMPLETE]
