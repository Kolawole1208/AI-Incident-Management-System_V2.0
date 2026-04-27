# Webhook Troubleshooting Guide

This guide helps diagnose and fix common webhook integration issues.

## Diagnostic Checklist

### Before Troubleshooting

1. [ ] Have the webhook URLs from Azure Portal
2. [ ] `.env` file is updated with actual URLs
3. [ ] Backend server was restarted after updating `.env`
4. [ ] You can reach https://portal.azure.com (Azure is accessible)
5. [ ] You have internet connectivity

## Common Issues & Solutions

### Issue 1: "✗ URL not provided" When Testing

**Symptoms:**
- Test script says "URL not provided"
- Even with `--from-env` flag

**Diagnosis:**
```bash
# Check .env file exists and has content
cat backend/.env | grep LOGIC_APP

# Check current directory
pwd
```

**Solutions:**

1. **Missing .env file**
   ```bash
   # Verify .env exists in backend directory
   ls -la backend/.env
   
   # If missing, copy from template
   cp backend/.env.example backend/.env
   ```

2. **URLs not populated**
   ```bash
   # Edit .env and add actual webhook URLs
   nano backend/.env
   # Add: LOGIC_APP_TRIGGER_URL=https://prod-...
   # Add: FABRIC_PIPELINE_TRIGGER_URL=https://adf. ...
   ```

3. **Comments blocking URLs**
   ```bash
   # Check if lines are commented out
   grep "^LOGIC_APP" backend/.env
   
   # If output is empty, remove the # character
   nano backend/.env
   ```

4. **Environment not loaded**
   ```bash
   # Verify python-dotenv is installed
   pip install python-dotenv
   
   # Run test with explicit path
   python -c "import sys; sys.path.insert(0, 'backend'); from dotenv import load_dotenv; load_dotenv('backend/.env'); import os; print('LOGIC_APP:', os.getenv('LOGIC_APP_TRIGGER_URL'))"
   ```

### Issue 2: "Connection error: Name or service not known"

**Symptoms:**
- Test shows connection error
- System cannot reach the webhook URL

**Causes:**
- Invalid URL format
- Typo in URL
- URL was truncated when copying
- Logic Apps resource doesn't exist

**Diagnosis:**
```bash
# Check URL format
cat backend/.env | grep LOGIC_APP

# Try to reach it with curl
curl -I "https://prod-xx.logic.azure.com"

# Check if domain exists
nslookup prod-xx.logic.azure.com
```

**Solutions:**

1. **Verify URL completeness**
   - [ ] URL should start with `https://prod-`
   - [ ] URL should contain workflow ID
   - [ ] URL should end with `&sig=xxxxx` or `&code=xxxxx`
   - [ ] Total length > 200 characters

2. **Re-copy from Azure Portal**
   ```
   In Azure Portal:
   1. Logic Apps > Your-App > Workflow Designer
   2. Click on "HTTP" trigger
   3. Copy entire "HTTP POST URL"
   4. Paste into backend/.env
   5. Verify no extra spaces
   ```

3. **Check Logic Apps exists**
   ```bash
   # Use Azure CLI to list Logic Apps
   az logicapp list --output table
   
   # If empty, create one:
   # Follow: AZURE_WEBHOOKS_SETUP.md Part 1
   ```

### Issue 3: "401 Unauthorized"

**Symptoms:**
- Response Code: 401
- Error message mentions authentication or signature

**Causes:**
- Missing signature/code parameter in URL
- URL signature expired
- Wrong URL copied

**Diagnosis:**
```bash
# Check if URL has signature parameter
cat backend/.env | grep LOGIC_APP | grep -i "sig\|code"

# Expected: should contain &sig= or &code= at the end
```

**Solutions:**

1. **Regenerate webhook URL in Azure Portal**
   ```
   Steps:
   1. Logic Apps > Your-App > Workflow Designer
   2. Click "HTTP" trigger
   3. Click "..." menu
   4. Click "Delete"
   5. Add new HTTP trigger
   6. Copy new HTTP POST URL
   7. Update backend/.env
   8. Restart backend
   ```

2. **Ensure full URL is copied**
   - [ ] URL starts with: `https://prod-`
   - [ ] URL contains: `/workflows/`
   - [ ] URL contains: `/triggers/`
   - [ ] URL ends with: `&sig=...` (long alphanumeric string)
   - [ ] No truncation at line breaks

3. **Verify character encoding**
   ```bash
   # Check for BOM or special characters
   file backend/.env
   # Should show: ASCII text
   
   # If shows "UTF-8 with BOM", convert it:
   dos2unix backend/.env
   ```

### Issue 4: "404 Not Found"

**Symptoms:**
- Response Code: 404
- Webhook endpoint doesn't exist

**Causes:**
- Logic Apps workflow is deleted
- Wrong URL pasted
- Different Logic Apps account or subscription

**Diagnosis:**
```bash
# Check if Logic Apps exists
az logicapp show --name my-logic-app --resource-group my-rg

# Check if workflow is published
az logicapp workflow show --name MyWorkflow --logic-app-name my-logic-app --resource-group my-rg
```

**Solutions:**

1. **Recreate Logic Apps**
   - [ ] Follow `.azure/AZURE_WEBHOOKS_SETUP.md` Part 1
   - [ ] Create new Logic Apps resource
   - [ ] Copy new webhook URL
   - [ ] Update `.env` file

2. **Verify correct subscription**
   ```bash
   # Check current subscription
   az account show
   
   # If wrong, switch subscription:
   az account set --subscription "SUBSCRIPTION_ID"
   ```

3. **Deploy from Bicep template**
   ```bash
   bash .azure/deploy-webhooks.sh
   # Provides fresh deployement with correct URLs
   ```

### Issue 5: "500 Server Error"

**Symptoms:**
- Response Code: 500
- Internal server error from Logic Apps

**Causes:**
- Logic Apps workflow has errors
- Email action misconfigured
- Storage action misconfigured
- Missing Cloud Connections (email connector)

**Diagnosis:**
1. Go to Azure Portal
2. Navigate to Logic Apps
3. Click "Runs" tab
4. Find failed run
5. Click on it to see error details

**Solutions:**

1. **Check email connector**
   ```
   In Logic Apps Designer:
   1. Look for email action (Send an Email)
   2. Check if it shows red error indicator
   3. Click on it and verify settings:
      - From: correct email address
      - To: recipient email
      - Subject: configured
      - Body: configured
   ```

2. **Check Table Storage action**
   ```
   In Logic Apps Designer:
   1. Look for "Insert Entity" action
   2. Click on ellipsis (...) if showing errors
   3. Verify connection to Storage Account is valid
   4. Verify table name exists
   ```

3. **Retry workflow**
   - [ ] Click "Resubmit" in failed run
   - [ ] Check Logic Apps logs for errors
   - [ ] Fix errors in workflow
   - [ ] Re-test webhook

4. **Review Logic Apps logs**
   ```bash
   # Get workflow run history
   az logicapp workflow list-run-history \
     --logic-app-name my-app \
     --resource-group my-rg \
     --output table
   ```

### Issue 6: Test Passes But Backend Doesn't Receive Response

**Symptoms:**
- `python .azure/test_webhooks.py` shows success
- But backend logs don't show webhook calls
- Or backend logs show webhook failures

**Causes:**
- Backend .env not updated
- Backend not restarted
- Different URLs in test vs backend
- Backend environment variables not loaded

**Diagnosis:**
```bash
# Check backend is running
ps aux | grep uvicorn

# Check backend logs on startup
# Look for lines like:
# ✓ Logic Apps webhook configured
# ✓ Fabric pipeline webhook configured

# Or look for warnings like:
# ⚠ Logic Apps webhook NOT configured

# Check .env is readable by backend
ls -la backend/.env
chmod 644 backend/.env
```

**Solutions:**

1. **Restart backend server**
   ```bash
   # Stop current server (Ctrl+C in terminal)
   
   # Start fresh
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Verify .env is loaded**
   ```bash
   # Check backend startup log for webhook config status
   # Should see:
   # ✓ Logic Apps webhook configured: https://prod-...
   # ✓ Fabric pipeline webhook configured: https://adf...
   
   # If shows warnings (⚠), URLs are missing from .env
   ```

3. **Update .env and restart**
   ```bash
   # Edit .env with actual URLs
   nano backend/.env
   
   # Verify changes were saved
   cat backend/.env | grep LOGIC_APP
   
   # Restart backend (from different terminal)
   cd backend && python -m uvicorn app.main:app --reload
   ```

### Issue 7: "Request timed out"

**Symptoms:**
- Test shows "Request timed out (30 seconds)"
- Webhook takes too long to respond

**Causes:**
- Azure service is slow
- Network latency
- Logic Apps workflow is slow
- Temporary Azure service issue

**Solutions:**

1. **Verify Azure service is responsive**
   ```bash
   # Test with curl
   time curl -X POST "YOUR_LOGIC_APP_URL" \
     -H "Content-Type: application/json" \
     -d '{"message":"test","type":"test"}'
   
   # Should complete in < 5 seconds
   ```

2. **Check Logic Apps performance**
   - [ ] Go to Logic Apps Runs
   - [ ] Check how long runs take
   - [ ] If > 30 seconds, optimize workflow:
     - Remove unnecessary actions
     - Parallelize independent actions
     - Review email sending latency

3. **Wait and retry**
   - [ ] Azure services can be temporarily slow
   - [ ] Wait 1-2 minutes and try again
   - [ ] If consistent timeout, contact Azure Support

### Issue 8: Webhook Calls But Nothing Happens

**Symptoms:**
- Backend logs show successful webhook calls
- But no email received, no Table Storage entries

**Causes:**
- Logic Apps workflow exists but has no actions
- Email connector not configured
- Storage connection failed
- Table doesn't exist

**Diagnosis:**
1. Go to Azure Portal > Logic Apps > Runs
2. Check if run succeeded (green checkmark)
3. Click run to see which actions executed
4. Check action outputs for errors

**Solutions:**

1. **Add email action to Logic Apps**
   ```
   In Logic Apps Designer:
   1. Click "+ New Step"
   2. Search for "Office 365 Outlook"
   3. Select "Send an email"
   4. Configure:
      - From: your email
      - To: recipient email
      - Subject: "Incident Alert"
      - Body: @{triggerBody()}
   5. Click Save
   ```

2. **Add Table Storage action**
   ```
   In Logic Apps Designer:
   1. Click "+ New Step"
   2. Search for "Azure Table Storage"
   3. Select "Insert entity"
   4. Configure:
      - Storage account: select your account
      - Table: alerts
      - Entity: JSON from trigger body
   5. Click Save
   ```

3. **Test workflow manually**
   ```
   In Logic Apps Designer:
   1. Click "Run" button
   2. Provide sample input
   3. Check execution results
   ```

### Issue 9: Can't Find Webhook URL in Azure Portal

**Symptoms:**
- Can't locate HTTP POST URL in Logic Apps
- No trigger shown in workflow

**Causes:**
- Logic Apps workflow not created
- Workflow has no HTTP trigger
- Using wrong Logic Apps account

**Diagnosis:**
```bash
# List all Logic Apps
az logicapp list --output table

# List workflows in a Logic App
az logicapp workflow list --logic-app-name my-app --resource-group my-rg --output table
```

**Solutions:**

1. **Ensure Logic Apps exists**
   ```bash
   # If list is empty, create new Logic Apps resource
   # Follow: AZURE_WEBHOOKS_SETUP.md Part 1
   ```

2. **Create HTTP trigger**
   ```
   In Logic Apps Designer:
   1. Click "+ New step" or create blank workflow
   2. Search for "Request"
   3. Select "When a HTTP request is received"
   4. In request body JSON schema, paste:
      {
        "properties": {
          "message": {"type": "string"},
          "type": {"type": "string"}
        },
        "type": "object"
      }
   5. Save
   6. Trigger URL appears above the trigger
   ```

### Issue 10: Test Works, Backend Logs Show Calls, But URLs Are Different

**Symptoms:**
- Test script shows one URL
- Backend logs show different URL
- Webhook called with different parameters

**Causes:**
- Multiple URLs in `.env` (correct one commented out)
- Backend using old environment variables
- Different .env files being loaded

**Diagnosis:**
```bash
# Check .env for duplicates
grep LOGIC_APP backend/.env

# Check for commented lines
cat backend/.env | grep "^#.*LOGIC_APP"

# Verify which .env is being loaded
cd backend && python -c "from dotenv import load_dotenv; import os; load_dotenv('.env'); print(os.getenv('LOGIC_APP_TRIGGER_URL'))"
```

**Solutions:**

1. **Clean up .env**
   ```bash
   # Remove duplicate lines
   # Keep only one LOGIC_APP_TRIGGER_URL
   # Keep only one FABRIC_PIPELINE_TRIGGER_URL
   
   # Uncomment the actual URLs (remove #)
   nano backend/.env
   
   # Verify:
   grep "^LOGIC_APP" backend/.env  # Should show 1 line
   grep "^FABRIC" backend/.env     # Should show 1 line
   ```

2. **Restart backend**
   ```bash
   # Kill current backend process
   pkill -f "uvicorn"
   
   # Start fresh with updated .env
   cd backend && python -m uvicorn app.main:app --reload
   ```

## Verification Steps

### To Verify Everything Is Working

Run this test sequence:

```bash
# 1. Test webhook connectivity
python .azure/test_webhooks.py --from-env

# Expected: Both webhooks respond with 200/202/204

# 2. Check backend logs on startup
cd backend && python -m uvicorn app.main:app --reload
# Look for: ✓ Logic Apps webhook configured
# Look for: ✓ Fabric pipeline webhook configured

# 3. Create test incident
curl -X POST http://localhost:8000/api/incidents \
  -H "Content-Type: application/json" \
  -d '{"title":"Webhook Test","description":"Testing webhooks","severity":1}'

# Expected: Response with incident ID

# 4. Trigger analysis
curl -X POST http://localhost:8000/api/incidents/1/analyze

# Expected: Analysis completes, webhooks called

# 5. Verify Azure Portal
# Logic Apps: Check Runs tab, should see execution
# Data Factory: Check Pipeline runs, should see execution
# Table Storage: Check audit table for entries
```

## Getting Help

If you're still stuck:

1. **Collect diagnostic info**
   ```bash
   # Save these for support/debugging
   echo "=== URLs ===" >> debug.txt
   cat backend/.env | grep LOGIC_APP >> debug.txt
   cat backend/.env | grep FABRIC >> debug.txt
   
   echo "=== Backend Test ===" >> debug.txt
   python .azure/test_webhooks.py --from-env >> debug.txt 2>&1
   
   echo "=== Backend Startup ===" >> debug.txt
   cd backend && python -m uvicorn app.main:app --reload &
   sleep 5
   # Stop server and save logs
   ```

2. **Share diagnostic output** with support

3. **Reference resources**
   - `.azure/QUICK_REFERENCE.md` - Quick commands
   - `.azure/AZURE_WEBHOOKS_SETUP.md` - Setup steps
   - `.azure/WEBHOOK_TESTING_GUIDE.md` - Testing details
   - Azure support: https://support.microsoft.com/azure

4. **Check Azure Docs**
   - [Logic Apps Troubleshooting](https://docs.microsoft.com/azure/logic-apps/troubleshoot-logic-apps)
   - [Data Factory Issues](https://docs.microsoft.com/azure/data-factory/troubleshoot-guides)
   - [Storage Account Issues](https://docs.microsoft.com/azure/storage/common/storage-troubleshooting-guidance)

---

**Still having issues?** Post your error message and diagnostic output to get help faster!
