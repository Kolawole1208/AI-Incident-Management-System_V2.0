# 🔧 Azure Fabric Pipeline Setup for Automated Incident Fixes

## Overview

The Fabric Pipeline enables **automated remediation** for detected incidents. The system analyzes incidents and triggers fixes without manual intervention.

### Workflow
```
Incident Detected → AI Analysis → Decision → Trigger Fix → Fabric Pipeline → Auto-Remediation → Status Update
```

---

## 🎯 Part 1: Setup Azure Data Factory (Alternative to Fabric)

### Option A: Using Azure Data Factory (Recommended for now)

#### Step 1: Create Data Factory Resource

```bash
# Login to Azure
az login
az account set --subscription YOUR_SUBSCRIPTION_ID

# Create resource group if needed
az group create --name incident-ai-rg --location eastus

# Create Data Factory
az datafactory create \
  --resource-group incident-ai-rg \
  --name incident-auto-fix-adf \
  --location eastus
```

#### Step 2: Create Pipeline Trigger Webhook

1. Go to **Azure Portal** → **Data Factories** → `incident-auto-fix-adf`
2. Click **Open Azure Data Factory Studio**
3. Go to **Manage** → **Triggers**
4. Click **+ New**
5. Select **Event-based trigger**
6. Configure:
   - **Name**: `IncidentFixTrigger`
   - **Event type**: **Storage events**
   - **Blob path begins with**: `/incidents/`
   - **Blob path ends with**: `.json`

OR use **Webhook Trigger** for direct HTTP calls:

1. Click **+ New** → **Webhook Trigger**
2. Configure:
   - **Name**: `IncidentFixWebhookTrigger`
   - **Event type**: **Custom event**

#### Step 3: Create Pipeline

1. Go to **Author** → **Pipelines**
2. Click **+ New** → **Pipeline**
3. Name it: `IncidentAutoFixPipeline`

#### Step 4: Add Activities

**Activity 1: Web Activity - Log Fix Request**

```json
{
  "name": "LogFixRequest",
  "type": "WebActivity",
  "linkedServiceName": {
    "referenceName": "YourLoggerAPI",
    "type": "LinkedServiceReference"
  },
  "typeProperties": {
    "url": "https://your-logging-service.com/log",
    "method": "POST",
    "headers": {
      "Content-Type": "application/json"
    },
    "body": {
      "incident_id": "@{pipeline().parameters.incident_id}",
      "action": "fix_started",
      "timestamp": "@{utcNow()}"
    }
  }
}
```

**Activity 2: Execute Fix Logic**

Create a **Databricks Notebook** or **Python Script Activity**:

```python
# Fix script for database incidents
import json
import requests
from typing import Dict, Any

def handle_database_fix(incident_data: Dict[str, Any]) -> Dict[str, Any]:
    """Fix database connection issues"""
    try:
        # Attempt to restart database service
        incident_id = incident_data.get('incident_id')
        service = incident_data.get('service_impacted')
        
        # Log action
        print(f"🔧 Fixing {service} for incident {incident_id}")
        
        # Simulate fix (in production, call actual APIs)
        result = {
            "incident_id": incident_id,
            "action": "database_restart",
            "status": "success",
            "details": f"Database service {service} restarted successfully"
        }
        
        return result
    except Exception as e:
        return {
            "incident_id": incident_data.get('incident_id'),
            "status": "failed",
            "error": str(e)
        }

def handle_api_fix(incident_data: Dict[str, Any]) -> Dict[str, Any]:
    """Fix API performance issues"""
    try:
        incident_id = incident_data.get('incident_id')
        
        print(f"🔧 Fixing API performance for incident {incident_id}")
        
        # Simulate scaling up API servers
        result = {
            "incident_id": incident_id,
            "action": "api_scale_up",
            "status": "success",
            "details": "API instances scaled from 2 to 5 replicas"
        }
        
        return result
    except Exception as e:
        return {
            "incident_id": incident_data.get('incident_id'),
            "status": "failed",
            "error": str(e)
        }

def handle_payment_fix(incident_data: Dict[str, Any]) -> Dict[str, Any]:
    """Fix payment processing issues"""
    try:
        incident_id = incident_data.get('incident_id')
        
        print(f"🔧 Fixing payment processing for incident {incident_id}")
        
        # Failover to backup payment gateway
        result = {
            "incident_id": incident_id,
            "action": "payment_failover",
            "status": "success",
            "details": "Failover to backup payment gateway initiated"
        }
        
        return result
    except Exception as e:
        return {
            "incident_id": incident_data.get('incident_id'),
            "status": "failed",
            "error": str(e)
        }

def main(incident_data: Dict[str, Any]) -> Dict[str, Any]:
    """Route fix based on incident type"""
    service = incident_data.get('service_impacted', '').lower()
    
    if 'database' in service or 'db' in service:
        return handle_database_fix(incident_data)
    elif 'api' in service or 'service' in service:
        return handle_api_fix(incident_data)
    elif 'payment' in service:
        return handle_payment_fix(incident_data)
    else:
        return {
            "incident_id": incident_data.get('incident_id'),
            "status": "skipped",
            "reason": f"No automated fix for service: {service}"
        }

# Main execution
if __name__ == "__main__":
    # This would be called from Azure Data Factory
    incident_data = {
        "incident_id": "INC-12345",
        "service_impacted": "database",
        "description": "Database connection timeout"
    }
    result = main(incident_data)
    print(json.dumps(result, indent=2))
```

**Activity 3: Send Result Back**

```json
{
  "name": "NotifyFixCompletion",
  "type": "WebActivity",
  "typeProperties": {
    "url": "http://localhost:8000/api/v1/incidents/@{pipeline().parameters.incident_id}/fix-status",
    "method": "PUT",
    "body": {
      "status": "fixed",
      "fix_action": "@{activity('ExecuteFix').output.action}",
      "fix_details": "@{activity('ExecuteFix').output.details}"
    }
  }
}
```

#### Step 5: Get Webhook URL

1. Go to **Manage** → **Triggers** → **IncidentFixWebhookTrigger**
2. Find **Webhook URL** section
3. Copy the URL (format):
   ```
   https://{region}.azure.com/subscriptions/{subscription}/resourceGroups/{rg}/providers/Microsoft.DataFactory/factories/{factory}/integrationruntimes/{runtime}/trigger/{trigger}/webhook?code={code}
   ```

---

## 🎯 Part 2: Setup Azure Fabric (Modern Alternative)

### Option B: Using Microsoft Fabric Notebooks

#### Step 1: Create Fabric Workspace

1. Go to [fabric.microsoft.com](https://fabric.microsoft.com)
2. Create new **Workspace**: `incident-automation`
3. Go to **Notebooks** → **Create New Notebook**

#### Step 2: Create Incident Fix Notebook

```python
# Notebook: incident_auto_fix.py
# PySpark notebook for automated incident remediation

import requests
import json
from datetime import datetime

class IncidentAutoFix:
    def __init__(self):
        self.api_base = "http://incident-api.your-domain.com"
        self.fixes_executed = []
    
    def fix_database_incident(self, incident_id: str) -> dict:
        """Remediate database issues"""
        try:
            print(f"📊 Fixing database incident {incident_id}")
            
            # In production, call actual database management APIs
            response = {
                "incident_id": incident_id,
                "fix_type": "database_restart",
                "timestamp": datetime.now().isoformat(),
                "status": "success",
                "message": "Database connection pool restarted"
            }
            
            return response
        except Exception as e:
            return {
                "incident_id": incident_id,
                "status": "failed",
                "error": str(e)
            }
    
    def fix_api_incident(self, incident_id: str) -> dict:
        """Remediate API performance issues"""
        try:
            print(f"🚀 Scaling API for incident {incident_id}")
            
            response = {
                "incident_id": incident_id,
                "fix_type": "api_autoscaling",
                "timestamp": datetime.now().isoformat(),
                "status": "success",
                "message": "API scaled to 5 replicas"
            }
            
            return response
        except Exception as e:
            return {
                "incident_id": incident_id,
                "status": "failed",
                "error": str(e)
            }
    
    def fix_payment_incident(self, incident_id: str) -> dict:
        """Remediate payment processing issues"""
        try:
            print(f"💳 Activating payment failover for incident {incident_id}")
            
            response = {
                "incident_id": incident_id,
                "fix_type": "payment_gateway_failover",
                "timestamp": datetime.now().isoformat(),
                "status": "success",
                "message": "Switched to backup payment gateway"
            }
            
            return response
        except Exception as e:
            return {
                "incident_id": incident_id,
                "status": "failed",
                "error": str(e)
            }
    
    def execute_fix(self, incident_data: dict) -> dict:
        """Route and execute fix based on incident type"""
        service = incident_data.get('service_impacted', '').lower()
        incident_id = incident_data.get('incident_id')
        
        print(f"🔧 Processing fix for {service}")
        
        if 'database' in service:
            return self.fix_database_incident(incident_id)
        elif 'api' in service:
            return self.fix_api_incident(incident_id)
        elif 'payment' in service:
            return self.fix_payment_incident(incident_id)
        else:
            return {
                "incident_id": incident_id,
                "status": "skipped",
                "reason": f"No automated fix for {service}"
            }

# Initialize and test
fixer = IncidentAutoFix()

# Example incident data
test_incident = {
    "incident_id": "INC-12345",
    "service_impacted": "database",
    "description": "Connection timeout"
}

result = fixer.execute_fix(test_incident)
print(json.dumps(result, indent=2))
```

#### Step 3: Configure Fabric Rest API

1. In Fabric, go to **Admin Portal** → **Capacity Settings**
2. Enable **Admin APIs**
3. Get your **Workspace ID** and **Notebook ID**
4. Create webhook endpoint to trigger notebook

---

## 🎯 Part 3: Connect Backend to Fabric Pipeline

### Step 1: Update .env

```bash
# Azure Data Factory
FABRIC_PIPELINE_TRIGGER_URL=https://{region}.azure.com/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.DataFactory/factories/{factory}/integrationruntimes/{runtime}/trigger/{trigger}/webhook?code={code}

# OR Fabric Notebook
FABRIC_NOTEBOOK_WORKSPACE_ID=your-workspace-id
FABRIC_NOTEBOOK_ID=your-notebook-id
FABRIC_NOTEBOOK_API_URL=https://api.fabric.microsoft.com/v1/workspaces
```

### Step 2: Update Agent Service

The `trigger_fix()` method in `agent_service.py` already sends fix requests:

```python
async def trigger_fix(self, incident_id: int, fix_description: str) -> str:
    """Trigger automated fix via Fabric pipeline"""
    payload = {
        "incident_id": incident_id,
        "fix_description": fix_description,
        "type": "fix",
        "timestamp": str(datetime.now())
    }
    
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(self.fabric_pipeline_url, json=payload)
    
    return response
```

### Step 3: Test Fix Workflow

```bash
# Create incident
curl -X POST http://localhost:8000/api/v1/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Database Connection Timeout",
    "description": "Connection pool exhausted",
    "service_impacted": "database",
    "affected_users": 500
  }'

# Trigger workflow (will send to Fabric)
curl -X POST http://localhost:8000/api/v1/ai/run-agent-workflow
```

---

## 📊 Configuration Examples

### Data Factory Pipeline JSON

```json
{
  "name": "IncidentAutoFixPipeline",
  "properties": {
    "description": "Automated incident remediation pipeline",
    "activities": [
      {
        "name": "ReceiveIncidentData",
        "type": "WebActivity",
        "dependsOn": [],
        "policy": {
          "timeout": "0.12:00:00",
          "retry": 2,
          "retryIntervalInSeconds": 30,
          "secureInput": false,
          "secureOutput": false
        },
        "userProperties": [],
        "typeProperties": {
          "url": "@pipeline().parameters.webhookUrl",
          "method": "POST",
          "body": "@pipeline().parameters.incidentData"
        }
      }
    ],
    "parameters": {
      "incident_id": {
        "type": "string"
      },
      "service_impacted": {
        "type": "string"
      },
      "fix_description": {
        "type": "string"
      }
    }
  }
}
```

---

## ✅ Implementation Checklist

- [ ] Create Azure Data Factory or Fabric workspace
- [ ] Create webhook trigger for incidents
- [ ] Implement fix logic for database issues
- [ ] Implement fix logic for API issues
- [ ] Implement fix logic for payment issues
- [ ] Get webhook URL from Fabric/ADF
- [ ] Update `.env` with webhook URL
- [ ] Test fix workflow end-to-end
- [ ] Monitor fix executions
- [ ] Document fix procedures

---

## 🔍 Monitoring & Testing

### Check Pipeline Runs

```bash
# View recent pipeline runs
az datafactory pipeline-run query-by-factory \
  --resource-group incident-ai-rg \
  --factory-name incident-auto-fix-adf
```

### Test Webhook Directly

```bash
curl -X POST "YOUR_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INC-TEST-001",
    "service_impacted": "database",
    "fix_description": "Restart database service"
  }'
```

---

## 🚀 Next Steps

1. Choose Fabric or Data Factory based on your needs
2. Create the pipeline resources in Azure
3. Test webhook integration
4. Implement service-specific fix logic
5. Monitor and optimize remediation success rates
