# 📊 Application Insights Monitoring Guide

## Overview

Your AI Incident Management System is now instrumented with **Azure Application Insights** for comprehensive telemetry and APM (Application Performance Monitoring).

### ✅ What's Monitored

#### **Automatic (via OpenTelemetry)**
- ✅ HTTP request/response metrics
- ✅ Database query performance (SQLAlchemy)
- ✅ External API calls (requests library)
- ✅ Exception tracking
- ✅ Performance timings

#### **Custom Tracking**
- ✅ Incident analysis performance
- ✅ AI agent workflow execution
- ✅ Notification delivery (email/Slack)
- ✅ Error context and severity

---

## 🚀 Quick Start

### 1. Install Dependencies

The telemetry packages have been added to `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 2. Set Connection String

The `APPLICATIONINSIGHTS_CONNECTION_STRING` is in your `.env` file:

```
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=32806ab9-1471-4d78-86b5-57f7ef47dd39;...
```

### 3. Run the Backend

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

When the app starts, you'll see:
```
✓ Azure Monitor OpenTelemetry initialized successfully
```

---

## 📈 Key Metrics Being Tracked

### **1. Incident Analysis**
- **Metric**: `incident_analysis`
- **Attributes**:
  - `incident.id` - Unique incident identifier
  - `incident.severity` - P1/P2/P3/P4
  - `duration_ms` - Analysis time in milliseconds
- **Example**: Incident #42 analyzed as P1 in 1200ms

### **2. AI Agent Workflow**
- **Metric**: `ai_agent_workflow`
- **Attributes**:
  - `incident.count` - Number of incidents processed
  - `duration_ms` - Total execution time
  - `error` - Error message if execution failed
- **Example**: Processed 5 incidents in 3400ms

### **3. Notifications**
- **Metric**: `notification_sent`
- **Attributes**:
  - `incident.id` - Associated incident
  - `notification.type` - 'email' or 'slack'
  - `notification.success` - true/false
- **Example**: Slack notification sent for incident #42

### **4. Exceptions**
- **Metric**: `exception`
- **Attributes**:
  - `exception.type` - Exception class name
  - `exception.message` - Error message
  - `context.*` - Additional context
- **Example**: OpenAI API timeout with context

---

## 🔍 Viewing Telemetry in Azure Portal

### Option 1: Azure Portal (Web Interface)

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Resource Groups** → **incidentMgtRg** → **incident-mgt-monitor**
3. You'll see the Application Insights resource

### Option 2: Application Insights Analytics

In the Application Insights blade:

1. Click **Logs** (or **Analytics**)
2. Run KQL queries to analyze data:

#### **Query: All Incident Analyses**
```kusto
customEvents
| where name == "incident_analysis"
| project timestamp, tostring(customDimensions["incident.id"]), 
          tostring(customDimensions["incident.severity"]),
          todouble(customDimensions["duration_ms"])
| order by timestamp desc
```

#### **Query: AI Agent Workflow Performance**
```kusto
customEvents
| where name == "ai_agent_workflow"
| project timestamp, 
          tolong(customDimensions["incident.count"]),
          todouble(customDimensions["duration_ms"]),
          customDimensions["error"]
| order by timestamp desc
```

#### **Query: Notification Success Rate**
```kusto
customEvents
| where name == "notification_sent"
| summarize 
    Total=count(),
    Successful=sumif(1, todoubletostring(customDimensions["notification.success"]) == "true"),
    Failed=sumif(1, tostring(customDimensions["notification.success"]) == "false")
    by tostring(customDimensions["notification.type"])
```

#### **Query: Average Response Times**
```kusto
requests
| summarize AvgResponseTime=avg(duration), 
            MaxResponseTime=max(duration),
            RequestCount=count()
            by name, resultCode
| order by AvgResponseTime desc
```

---

## 📊 Creating Dashboards

### 1. Performance Dashboard

In Application Insights → **Workbooks**:

1. Click **+ New**
2. Add tiles for:
   - **Requests**: Request count and average duration
   - **Failures**: Exception rate and error messages
   - **Custom Metrics**: Incident analysis performance
   - **Dependencies**: Database and API call performance

### 2. Incident Analysis Dashboard

Create a workbook showing:
- Incidents analyzed per hour
- Average analysis time by severity
- Success rate of AI analysis
- Top error categories

### 3. AI Workflow Dashboard

Track:
- Workflow execution frequency
- Average incidents per run
- Execution duration trends
- Error frequency and types

---

## 🚨 Setting Up Alerts

### Alert 1: High Incident Analysis Time

1. In Application Insights → **Alerts**
2. Click **+ New alert rule**
3. **Condition**: Custom log search
4. **Query**:
```kusto
customEvents
| where name == "incident_analysis"
| where todouble(customDimensions["duration_ms"]) > 5000
```
5. **Action**: Send email when > 2 incidents in 15 minutes

### Alert 2: AI Workflow Failures

1. **Condition**: Custom log search
2. **Query**:
```kusto
customEvents
| where name == "ai_agent_workflow"
| where customDimensions["error"] != ""
```
3. **Action**: Send email + Teams notification

### Alert 3: API Errors

1. **Condition**: Requests failed
2. **Configure**:
   - Threshold: > 5 failed requests
   - Time window: 5 minutes
   - Severity: Medium
3. **Action**: Notify incident team

---

## 📱 Live Metrics

### View Real-Time Data

1. In Application Insights → **Live Metrics Stream**
2. See live:
   - Incoming requests
   - Server response time
   - Failed requests
   - Dependency calls

---

## 🔐 Security & Retention

### Data Retention
- Default: **90 days** (free tier)
- Can extend to 730 days (requires costs)

### Access Control
- Uses Azure RBAC
- Assign roles in resource group:
  - `Monitoring Reader` - View only
  - `Monitoring Contributor` - Edit dashboards
  - `Owner` - Full access

---

## 🛠️ Troubleshooting

### Telemetry Not Appearing?

1. **Check Connection String**:
   ```bash
   echo $APPLICATIONINSIGHTS_CONNECTION_STRING
   ```

2. **Check Logs** (in backend):
   ```
   ✓ Azure Monitor OpenTelemetry initialized successfully
   ```

3. **Wait for Data**:
   - Data appears in Application Insights with ~1-2 minute delay

4. **Verify Application Is Running**:
   ```bash
   curl http://localhost:8000/health
   ```

### Missing Custom Events?

1. Ensure telemetry initialization:
   ```python
   TelemetryService.initialize()  # Called in app startup
   ```

2. Create an incident to trigger telemetry:
   ```bash
   curl -X POST http://localhost:8000/api/v1/incidents \
     -H "Content-Type: application/json" \
     -d '{"title": "Test", "description": "Test incident"}'
   ```

---

## 📈 Next Steps

### Recommended Configuration:

1. **Create Production Dashboard** - For executive visibility
2. **Set Up Alerts** - For critical issues
3. **Enable Distributed Tracing** - Track requests across services
4. **Export Logs** - Send to Azure Storage for long-term archival
5. **Create Weekly Reports** - System health and trends

---

## 📚 Resources

- [Azure Monitor Documentation](https://learn.microsoft.com/azure/azure-monitor/)
- [OpenTelemetry Documentation](https://opentelemetry.io/)
- [KQL Query Language](https://learn.microsoft.com/kusto/query/)
- [Application Insights SDK](https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview)

---

## 💡 Custom Telemetry Examples

### Add Custom Metric

```python
from app.monitoring import TelemetryService

# Track incident escalation
TelemetryService.track_incident_analysis(
    incident_id="INC-123",
    severity="P1",
    duration_ms=1500
)
```

### Track Business Events

```python
# In your services
from app.monitoring import TelemetryService

def send_slack_notification(incident_id, success):
    TelemetryService.track_notification_sent(
        incident_id=incident_id,
        notification_type="slack",
        success=success
    )
```

### Track Exceptions

```python
try:
    # your code
except Exception as e:
    TelemetryService.track_exception(e, {
        "incident_id": 123,
        "service": "ai_analysis"
    })
```

---

## ✅ Checklist: Monitoring Setup Complete

- ✅ Application Insights resource created
- ✅ OpenTelemetry SDK configured
- ✅ FastAPI instrumentation enabled
- ✅ Custom metrics for business logic
- ✅ Connection string in .env
- ✅ Telemetry initialization in app startup
- ✅ Exception tracking enabled

**Your system is now production-ready with comprehensive monitoring!** 🎉

---

**Created**: April 22, 2026  
**Status**: Ready for Monitoring Integration  
**Next Phase**: Deploy to Azure and monitor production metrics
