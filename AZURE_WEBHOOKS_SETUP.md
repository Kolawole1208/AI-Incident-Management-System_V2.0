# Azure Logic Apps & Fabric Pipeline Webhook Setup

This guide will help you set up real Azure Logic Apps and Fabric pipelines to handle incident alerts and fixes triggered by the AI agent.

## Overview

The incident management system has three integration points:
1. **Alert Trigger** - Logic Apps workflow receives incident alerts and notifies teams
2. **Fix Trigger** - Fabric Pipeline receives fix instructions and executes automated remediations
3. **Webhook URLs** - Both are registered in `.env` for the agent to call

---

## Part 1: Azure Logic Apps (Alert Webhook)

### Step 1: Create Logic App

1. Go to [Azure Portal](https://portal.azure.com)
2. Search for **Logic Apps** and click **Create**
3. Fill in:
   - **Resource Group**: same as your incident management system
   - **Logic App Name**: `incident-alert-workflow`
   - **Region**: same as your OpenAI resource
4. Click **Review + Create** → **Create**

### Step 2: Create HTTP Trigger

1. Once Logic App is created, open it
2. Click **Logic App Designer**
3. Select **When a HTTP request is received** trigger
4. In **Request Body JSON Schema**, paste this:

```json
{
  "type": "object",
  "properties": {
    "message": {
      "type": "string"
    },
    "type": {
      "type": "string"
    }
  }
}
```

### Step 3: Add Alert Actions

Add these actions to the workflow:

**Action 1: Send Email Notification**
1. Click **+ New step**
2. Search for **Send an email** (use Office 365 Outlook)
3. Configure:
   - **To**: your email or team's email
   - **Subject**: `🚨 Incident Alert: @{triggerBody()?['message']}`
   - **Body**: 
     ```
     Alert Type: @{triggerBody()?['type']}
     
     Message: @{triggerBody()?['message']}
     
     Time: @{utcNow()}
     ```

**Action 2: Save Alert to Table Storage (Optional)**
1. Click **+ New step**
2. Search for **Insert Entity** (Azure Table Storage)
3. Create or select a storage account and table named `IncidentAlerts`

### Step 4: Get Webhook URL

1. Click the trigger **When a HTTP request is received**
2. Copy the **HTTP POST URL** at the top
3. Save this URL - you'll need it in Step 6

---

## Part 2: Azure Data Factory (Fabric Pipeline Alternative)

### Option A: Using Azure Data Factory (Recommended)

#### Step 1: Create Data Factory

1. Go to [Azure Portal](https://portal.azure.com)
2. Search for **Data Factories** and click **Create**
3. Fill in:
   - **Name**: `incident-fix-pipeline`
   - **Resource Group**: same as your incident system
   - **Region**: same as your OpenAI resource
4. Click **Review + Create** → **Create**

#### Step 2: Create HTTP Trigger Pipeline

1. Open Data Factory and click **Author**
2. Click **+** → **Pipeline**
3. Name it `IncidentFixWorkflow`
4. Add a **Web Activity**:
   - **Name**: `ExecuteFix`
   - **URL**: `https://your-fix-endpoint.com/fix` (can be any internal endpoint)
   - **Method**: `POST`
   - **Body**: `@activity('').output` or hardcode test body
5. **Publish** the pipeline

#### Step 3: Get Pipeline Webhook URL

1. Click the pipeline **Trigger** button (at top)
2. Click **Trigger now** or **Add trigger**
3. Select **New trigger** → **Webhook**
4. Configure:
   - **Name**: `incidentFixTrigger`
   - **Status**: Enabled
5. Click **Create** and copy the **Webhook URL**
6. Save this URL - you'll need it in Step 6

---

## Part 3: Update Environment Variables

### Step 4: Add Webhook URLs to `.env`

Edit `backend/.env` and add:

```dotenv
# Azure Logic Apps Alert Webhook
LOGIC_APP_TRIGGER_URL=https://prod-<region>.logic.azure.com:443/workflows/<workflow-id>/triggers/manual/paths/invoke?api-version=2016-06-01&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=<signature>

# Azure Data Factory Fix Pipeline Webhook
FABRIC_PIPELINE_TRIGGER_URL=https://<adf-name>.azure.com/subscriptions/<subscription-id>/resourceGroups/<resource-group>/providers/Microsoft.DataFactory/factories/<adf-name>/integrationruntimes/<runtime>/trigger/<trigger-name>/webhook?code=<code>
```

Replace the placeholder values with your actual URLs from Steps 1.4 and 2.3.

---

## Part 4: Testing

### Test Alert Workflow

```bash
curl -X POST "https://prod-<region>.logic.azure.com:443/workflows/<workflow-id>/triggers/manual/paths/invoke?..." \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Test Database Alert - Connection Failed",
    "type": "alert"
  }'
```

Check your email for the alert notification.

### Test Fix Pipeline

```bash
curl -X POST "https://<adf-name>.azure.com/subscriptions/.../trigger/<trigger-name>/webhook..." \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": 1,
    "fix_description": "Restart database service"
  }'
```

Monitor the pipeline run in Data Factory.

---

## Part 5: Verify Agent Integration

Once webhooks are configured, the agent will automatically:

1. **Detect incident**: Retrieve from database
2. **Analyze with Azure OpenAI**: Determine action (alert/fix/escalate)
3. **Execute action**:
   - If `alert`: POST to Logic Apps webhook → Email sent
   - If `fix`: POST to Data Factory webhook → Pipeline runs
   - If `escalate`: Log for manual review

### Test End-to-End

```bash
# Create incident via API
curl -X POST "http://localhost:8000/api/v1/incidents/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Production Database Down",
    "description": "Critical database server outage affecting all users",
    "service_impacted": "database",
    "affected_users": 5000
  }'

# Trigger agent workflow
curl -X POST "http://localhost:8000/api/v1/ai/run-agent-workflow"

# Check response - should have action and webhook call result
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Webhook URL not working | Verify the entire URL is copied correctly, check authentication |
| Email not received | Check spam folder, verify email address in Logic App |
| Pipeline not triggering | Ensure Data Factory webhook is enabled and URL is correct |
| Agent not calling webhooks | Check `.env` file has the URLs set, restart backend server |

---

## Next Steps

Once webhooks are live:
1. ✅ Agent detects incidents
2. ✅ Agent makes intelligent decisions
3. ✅ Agent triggers real Azure actions
4. Create Fabric notebooks for actual fix implementation
5. Add monitoring and alerting to track agent decisions
6. Integrate with incident tracking system (ServiceNow, Jira)
