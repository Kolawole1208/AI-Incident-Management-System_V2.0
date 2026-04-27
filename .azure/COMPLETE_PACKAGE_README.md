# Webhook Integration Complete Package

## Summary

You now have a complete, production-ready webhook integration package for the incident management system. This package enables Azure Logic Apps and Data Factory webhooks to automatically trigger alerts and fixes when incidents are detected.

## What Was Created

### 📚 Documentation Files

1. **QUICK_REFERENCE.md** (THIS IS YOUR STARTING POINT)
   - Common commands for testing and deployment
   - URL format examples
   - Quick troubleshooting links
   - 5-step setup process

2. **AZURE_WEBHOOKS_SETUP.md** (Comprehensive Setup Guide)
   - Detailed step-by-step instructions for Azure Portal
   - Logic Apps workflow configuration (Part 1)
   - Data Factory pipeline setup (Part 2)
   - Environment configuration (Part 3)
   - Testing procedures (Part 4)
   - Troubleshooting (Part 5)

3. **WEBHOOK_TESTING_GUIDE.md** (Testing Reference)
   - How to use the test script
   - Expected payloads and responses
   - Output examples (success and failure)
   - Test scenarios
   - Response code interpretation

4. **WEBHOOK_INTEGRATION_CHECKLIST.md** (Progress Tracker)
   - 7-phase checklist for complete integration
   - Prerequisites verification
   - Deployment options (automatic and manual)
   - Configuration steps
   - Testing procedures
   - Monitoring and troubleshooting
   - Production readiness checks

5. **TROUBLESHOOTING.md** (Problem Solver)
   - 10 common issues with solutions
   - Diagnostic commands
   - Verification procedures
   - Resource links for each issue

### 🛠️ Tools & Scripts

1. **test_webhooks.py** (Python Testing Script)
   - Tests Logic Apps webhook endpoint
   - Tests Fabric Pipeline webhook endpoint
   - Can load URLs from .env file
   - Provides colored output with status indicators
   - Usage: `python .azure/test_webhooks.py --from-env`

2. **deploy-webhooks.sh** (Deployment Script)
   - Automated Bicep template deployment
   - Creates all Azure resources in one command
   - Interactive setup process
   - Includes prerequisite checking
   - Usage: `bash .azure/deploy-webhooks.sh`

3. **webhooks.bicep** (Infrastructure as Code)
   - Bicep template for complete webhook infrastructure
   - Defines Logic Apps HTTP trigger and workflow
   - Defines Data Factory with webhook activity
   - Creates Storage Account for audit logs
   - Deployable via Azure CLI or Portal

### 🔧 Enhanced Backend Code

**backend/app/services/agent_service.py** (Improved)
- New `_log_webhook_status()` method
  - Logs webhook configuration on startup
  - Shows ✓ if webhooks are configured
  - Shows ⚠ if webhooks are missing
  
- Enhanced `trigger_alert()` method
  - Improved logging with timestamps
  - Handles status codes 200 and 202
  - 30-second timeout for Azure API calls
  - Better error messages with type info
  - Emoji-tagged log entries
  
- Enhanced `trigger_fix()` method
  - Includes timestamp in payload for audit trail
  - Handles status codes 200, 202, and 204
  - Error messages truncated to 200 characters
  - Better error categorization

### ⚙️ Configuration

**backend/.env** (Updated)
- Webhook URL configuration placeholders
- Documentation comments showing expected format
- Examples of what the URLs should look like
- Instructions on where to copy URLs from Azure

## Directory Structure

```
.azure/
├── QUICK_REFERENCE.md              ← START HERE
├── AZURE_WEBHOOKS_SETUP.md         ← Detailed instructions
├── WEBHOOK_TESTING_GUIDE.md        ← Testing reference
├── WEBHOOK_INTEGRATION_CHECKLIST.md ← Progress tracker
├── TROUBLESHOOTING.md              ← Problem solving
├── test_webhooks.py                ← Testing tool
├── deploy-webhooks.sh              ← Deployment script
├── webhooks.bicep                  ← Infrastructure template
└── COMPLETE_PACKAGE_README.md      ← This file

backend/
├── .env                            ← Configuration (MUST UPDATE)
└── app/services/agent_service.py   ← Webhook integration code
```

## Getting Started (5 Minutes)

### Step 1: Read the Quick Reference
```bash
cat .azure/QUICK_REFERENCE.md
```
This gives you an overview and common commands.

### Step 2: Deploy Azure Resources (Choose One)

**Option A - Automatic (Recommended)**
```bash
bash .azure/deploy-webhooks.sh
# Follow the prompts
# Deployment takes 5-10 minutes
```

**Option B - Manual Setup**
- Follow `.azure/AZURE_WEBHOOKS_SETUP.md` Part 1-2
- Copy webhook URLs when done

### Step 3: Update Configuration
```bash
# Edit backend/.env
nano backend/.env

# Add the webhook URLs you copied from Azure Portal:
# LOGIC_APP_TRIGGER_URL=https://prod-...&code=xxxxx
# FABRIC_PIPELINE_TRIGGER_URL=https://adf...
```

### Step 4: Test Webhooks
```bash
python .azure/test_webhooks.py --from-env

# Expected output:
# ✓ Logic Apps webhook is working!
# ✓ Fabric pipeline webhook is working!
```

### Step 5: Verify Backend Integration
```bash
cd backend
python -m uvicorn app.main:app --reload

# Check startup logs for:
# ✓ Logic Apps webhook configured
# ✓ Fabric pipeline webhook configured
```

## File-by-File Guide

### Use This File... | For This Purpose | When You Need To...
---|---|---
`QUICK_REFERENCE.md` | Quick commands and URL examples | Get started quickly or look up a command
`AZURE_WEBHOOKS_SETUP.md` | Complete setup instructions | Set up Azure resources step-by-step
`WEBHOOK_TESTING_GUIDE.md` | Testing reference | Test webhooks or understand test output
`WEBHOOK_INTEGRATION_CHECKLIST.md` | Progress tracking | Track what you've completed
`TROUBLESHOOTING.md` | Problem solving | Fix issues or errors
`test_webhooks.py` | Python test script | Test webhook connectivity
`deploy-webhooks.sh` | Deployment script | Deploy Azure resources automatically
`webhooks.bicep` | Infrastructure code | Review or customize Azure resources
`backend/.env` | Configuration | Add webhook URLs
`agent_service.py` | Webhook integration | Review the actual webhook code

## Key Concepts

### Workflow Architecture

```
1. User creates incident via API
         ↓
2. Agent analyzes incident
         ├→ Determines severity
         ├→ Identifies root cause
         └→ Suggests fix
         ↓
3. Agent triggers webhooks
         ├→ trigger_alert() → Logic Apps
         └→ trigger_fix() → Data Factory
         ↓
4. Azure services execute
         ├→ Logic Apps sends email
         └→ Data Factory logs fix
```

### Webhook URLs

**Logic Apps URL:**
- Format: `https://prod-XX.logic.azure.com/workflows/...`
- Contains: HTTP trigger signature
- Obtained from: Logic Apps → Designer → HTTP trigger
- Action: Sends email notification when called

**Data Factory URL:**
- Format: `https://adf.azure.com/api/integrationRuntimes/...`
- Contains: Integration runtime and authentication code
- Obtained from: Data Factory → Pipeline → Webhook activity
- Action: Executes fix pipeline when called

### Response Codes

| Code | Meaning | Next Step |
|------|---------|-----------|
| 200 | Success | Webhook processed |
| 202 | Accepted | Webhook queued for async processing |
| 204 | No Content | Webhook processed (no response body) |
| 401 | Unauthorized | Check webhook URL signature |
| 404 | Not Found | Check Azure resource exists |
| 500 | Server Error | Check Azure Portal logs |

## Success Indicators

You'll know the setup is working when:

✅ **Test Script Success**
```bash
✓ Logic Apps webhook is working!
✓ Fabric pipeline webhook is working!
```

✅ **Backend Startup**
```bash
✓ Logic Apps webhook configured: https://prod-...
✓ Fabric pipeline webhook configured: https://adf...
```

✅ **Email Reception**
- Email received in your inbox from Logic Apps workflow when incident is created

✅ **Azure Portal Verification**
- Logic Apps: "Runs" tab shows recent executions
- Data Factory: "Pipeline runs" shows webhook-triggered runs
- Table Storage: "Tables" contain audit log entries

## Common Next Steps After Setup

### Monitor Webhook Execution
```bash
# Check webhook calls in backend logs
cd backend && python -m uvicorn app.main:app --reload

# Look for lines like:
# INFO: Triggering alert webhook: https://prod-...
# INFO: Alert webhook response: 202 Accepted
```

### Customize Logic Apps Workflow
- Add additional email recipients
- Include incident details in email body
- Add Slack/Teams notifications
- Create incident tickets in Azure DevOps

### Enhance Data Factory Pipeline
- Add approval workflow before fix execution
- Log detailed execution results
- Send notifications on fix completion
- Integrate with ITSM tools

### Set Up Monitoring & Alerts
- Monitor webhook response times
- Alert on webhook failures
- Track fix success rates
- Generate incident reports

## Troubleshooting Quick Links

| Problem | Fix | Guide |
|---------|-----|-------|
| "Connection refused" | Check URL format | QUICK_REFERENCE.md |
| "401 Unauthorized" | Verify signature in URL | TROUBLESHOOTING.md Issue 3 |
| "404 Not Found" | Recreate Azure resource | TROUBLESHOOTING.md Issue 4 |
| "URL not provided" | Update backend/.env | TROUBLESHOOTING.md Issue 1 |
| Test passes, backend fails | Restart backend server | TROUBLESHOOTING.md Issue 6 |

## Support Resources

- **Microsoft Learn**: https://learn.microsoft.com/azure
- **Logic Apps Docs**: https://learn.microsoft.com/azure/logic-apps
- **Data Factory Docs**: https://learn.microsoft.com/azure/data-factory
- **Azure Support**: https://support.microsoft.com/azure

## Checklist: You're Ready When...

- [ ] You've read `QUICK_REFERENCE.md`
- [ ] Azure resources are deployed (Logic Apps + Data Factory created)
- [ ] Webhook URLs are copied from Azure Portal
- [ ] `backend/.env` is updated with actual URLs
- [ ] `python .azure/test_webhooks.py --from-env` shows ✓ for both webhooks
- [ ] Backend startup log shows "✓ Logic Apps webhook configured"
- [ ] You've created a test incident and verified webhook execution

## Files Modified in This Session

```
Created:
  .azure/test_webhooks.py                    - Python webhook testing script
  .azure/WEBHOOK_TESTING_GUIDE.md            - Testing documentation
  .azure/WEBHOOK_INTEGRATION_CHECKLIST.md    - Progress tracking checklist
  .azure/QUICK_REFERENCE.md                  - Quick commands and reference
  .azure/TROUBLESHOOTING.md                  - Troubleshooting guide
  .azure/COMPLETE_PACKAGE_README.md          - This file (package summary)

Already Created (from previous session):
  .azure/AZURE_WEBHOOKS_SETUP.md             - Comprehensive setup guide
  .azure/webhooks.bicep                      - Bicep infrastructure template
  .azure/deploy-webhooks.sh                  - Deployment automation script

Modified:
  backend/.env                               - Added webhook URL placeholders
  backend/app/services/agent_service.py      - Enhanced webhook methods
```

## Next Actions

1. **Immediate** (Next 5-10 minutes)
   - [ ] Read `QUICK_REFERENCE.md`
   - [ ] Run `bash .azure/deploy-webhooks.sh` OR follow `AZURE_WEBHOOKS_SETUP.md`

2. **Short Term** (Next 30 minutes)
   - [ ] Copy webhook URLs from Azure Portal
   - [ ] Update `backend/.env` with actual URLs
   - [ ] Run `python .azure/test_webhooks.py --from-env`

3. **Medium Term** (Next 1-2 hours)
   - [ ] Start backend server
   - [ ] Create test incident and verify webhooks
   - [ ] Check Azure Portal for execution evidence

4. **Long Term** (Next day)
   - [ ] Set up monitoring and alerting
   - [ ] Customize Logic Apps email template
   - [ ] Configure Data Factory pipeline actions
   - [ ] Test with real incident scenarios

## Key Files to Bookmark

- 📌 `QUICK_REFERENCE.md` - Commands and troubleshooting
- 📌 `AZURE_WEBHOOKS_SETUP.md` - Detailed setup instructions
- 📌 `TROUBLESHOOTING.md` - Problem-solving guide
- 📌 `backend/.env` - Your configuration file

---

## Final Notes

- **Backup your .env** - It contains webhook URLs that are unique to your Azure account
- **Keep URLs secret** - Don't commit .env to git or share webhook URLs publicly
- **Test before production** - Always test webhooks in a dev environment first
- **Monitor execution** - Check Azure Portal regularly to understand webhook behavior
- **Document customizations** - Keep notes on any changes to Logic Apps or Data Factory

## Getting Help

If you get stuck:

1. Check `TROUBLESHOOTING.md` for your specific issue
2. Review relevant guide (`SETUP.md`, `TESTING_GUIDE.md`, etc.)
3. Verify all prerequisites are met
4. Check Azure Portal for resource status
5. Review backend logs for error messages

---

**Ready to get started?** Read `QUICK_REFERENCE.md` next! 🚀
