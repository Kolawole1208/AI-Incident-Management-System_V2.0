# 🎯 START HERE - Webhook Integration Index

## Welcome! 👋

You have received a **complete webhook integration package** for your incident management system. This document helps you navigate everything that's been created.

---

## ✅ What You Have

### Complete Webhook Integration for Azure
- ✅ Logic Apps for alert notifications (email)
- ✅ Data Factory for fix execution and logging
- ✅ Storage Account for audit trails
- ✅ Enhanced Python backend service code
- ✅ Automated deployment scripts
- ✅ Comprehensive testing tools
- ✅ Complete documentation (2000+ lines)

---

## 📚 Documentation Files (Pick One Below)

### 🚀 **I want to get started RIGHT NOW**
→ Read: [QUICK_REFERENCE.md](QUICK_REFERENCE.md) (5 min read)
- Common commands you'll use
- URL examples
- 5-step setup process
- Troubleshooting links

### 📖 **I want complete step-by-step instructions**
→ Read: [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md) (30 min + Azure time)
- Part 1: Create Logic Apps workflow
- Part 2: Create Data Factory pipeline
- Part 3: Configure environment variables
- Part 4: Manual testing procedures
- Part 5: Troubleshooting

### 🧪 **I want to test webhooks**
→ Read: [WEBHOOK_TESTING_GUIDE.md](WEBHOOK_TESTING_GUIDE.md) (10 min read)
- How to use `test_webhooks.py`
- Test payloads and expected responses
- Success and failure examples
- Response code meanings
- Test scenarios

### ✓ **I want to track my progress**
→ Use: [WEBHOOK_INTEGRATION_CHECKLIST.md](WEBHOOK_INTEGRATION_CHECKLIST.md)
- 7 phases of integration
- 60+ checklist items
- Phase-by-phase guidance
- Progress tracking

### 🔧 **Something isn't working**
→ Read: [TROUBLESHOOTING.md](TROUBLESHOOTING.md) (Will fix your issue)
- 10 common issues with solutions
- Diagnostic commands
- Verification procedures
- Resource links

### 📦 **I want to understand the whole package**
→ Read: [COMPLETE_PACKAGE_README.md](COMPLETE_PACKAGE_README.md)
- Overview of entire package
- What gets created
- Architecture details
- Success criteria

### 📋 **I want a quick overview**
→ Read: [PACKAGE_CONTENTS.md](PACKAGE_CONTENTS.md) (This page)
- File descriptions
- Feature matrix
- Quick reference guide

---

## 🛠️ Tools & Scripts

### Python Testing Script
**File**: `test_webhooks.py`

**What it does**: Tests your Azure webhooks before deployment

**How to use**:
```bash
# Test using URLs from .env
python .azure/test_webhooks.py --from-env

# Test specific webhook
python .azure/test_webhooks.py --logic-app-url "https://prod-..."

# Test both with explicit URLs
python .azure/test_webhooks.py --logic-app-url "..." --fabric-url "..."
```

**Expected output**:
```
✓ Logic Apps webhook is working!
✓ Fabric pipeline webhook is working!
```

### Deployment Script
**File**: `deploy-webhooks.sh`

**What it does**: Automatically deploys all Azure resources

**How to use**:
```bash
bash .azure/deploy-webhooks.sh
# Follow the prompts
```

**Creates**:
- Logic Apps with HTTP trigger and email action
- Data Factory with webhook activity
- Storage Account with Table Storage
- All necessary connections

---

## 🏗️ Infrastructure & Code

### Bicep Template
**File**: `webhooks.bicep`

**What it defines**: Azure infrastructure as code
- Logic App resource
- Data Factory resource
- Storage Account with Table
- Connections and permissions

**How to use**: Deployed automatically by `deploy-webhooks.sh`

### Enhanced Backend Service
**File**: `backend/app/services/agent_service.py`

**What's new**:
- `_log_webhook_status()` - Shows webhook config on startup
- Enhanced `trigger_alert()` - Better logging and error handling
- Enhanced `trigger_fix()` - Includes timestamp for audit trail

**Status indicators**:
```
✓ Logic Apps webhook configured
✓ Fabric pipeline webhook configured
⚠ Webhook NOT configured (fix in .env)
```

### Configuration File
**File**: `backend/.env`

**What to add**:
```
LOGIC_APP_TRIGGER_URL=https://prod-XX.logic.azure.com:443/...
FABRIC_PIPELINE_TRIGGER_URL=https://XXX.azure.com/...
```

**Where to get these URLs**:
1. Logic Apps URL: Azure Portal → Logic Apps → HTTP trigger
2. Data Factory URL: Azure Portal → Data Factory → Pipeline trigger

---

## 🚀 5-Minute Quick Start

### Step 1: Choose Your Path (1 min)
- **Path A - Automated**: Deploy with `deploy-webhooks.sh` (recommended)
- **Path B - Manual**: Follow [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md)

### Step 2: Deploy Azure Resources (10-15 min)
**Path A**:
```bash
bash .azure/deploy-webhooks.sh
```

**Path B**: Follow setup guide manually in Azure Portal

### Step 3: Get Webhook URLs (2 min)
- Logic Apps URL from: Logic Apps Designer → HTTP trigger
- Data Factory URL from: Data Factory pipeline properties

### Step 4: Update Configuration (1 min)
```bash
nano backend/.env
# Add your webhook URLs
```

### Step 5: Test (1 min)
```bash
python .azure/test_webhooks.py --from-env
# Should show both webhooks working ✓
```

---

## 📊 File Organization

```
.azure/
├── 📄 START_HERE.md                      ← You are here!
│
├── 📚 DOCUMENTATION (Read One Below)
│   ├── QUICK_REFERENCE.md                ← Quick commands (5 min)
│   ├── AZURE_WEBHOOKS_SETUP.md           ← Detailed steps (30 min)
│   ├── WEBHOOK_TESTING_GUIDE.md          ← Testing reference (10 min)
│   ├── WEBHOOK_INTEGRATION_CHECKLIST.md  ← Progress tracker
│   ├── TROUBLESHOOTING.md                ← Fix issues
│   └── COMPLETE_PACKAGE_README.md        ← Full overview
│
├── 🛠️ TOOLS
│   ├── test_webhooks.py                  ← Python test script
│   └── deploy-webhooks.sh                ← Deployment script
│
└── 📋 INFRASTRUCTURE
    └── webhooks.bicep                    ← Azure resources
```

---

## 🎯 Choose Your Path

### "I want to get started in 5 minutes"
1. Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md) (2 min)
2. Run `bash .azure/deploy-webhooks.sh` (10 min)
3. Copy webhook URLs from Azure Portal
4. Update `backend/.env`
5. Run `python .azure/test_webhooks.py --from-env`

### "I want detailed step-by-step instructions"
1. Read [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md)
2. Follow Part 1: Create Logic Apps
3. Follow Part 2: Create Data Factory
4. Follow Part 3: Configure environment
5. Follow Part 4: Test
6. Follow Part 5: Troubleshoot if needed

### "I want to understand everything first"
1. Read [COMPLETE_PACKAGE_README.md](COMPLETE_PACKAGE_README.md)
2. Read [PACKAGE_CONTENTS.md](PACKAGE_CONTENTS.md)
3. Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
4. Then proceed with setup

### "Something is broken"
1. Check the error message
2. Go to [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
3. Find your issue (Issue 1-10)
4. Follow the solution

---

## 📞 Quick Navigation

| Need | File | Time |
|------|------|------|
| Quick setup | [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 5 min |
| Detailed setup | [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md) | 30 min |
| How to test | [WEBHOOK_TESTING_GUIDE.md](WEBHOOK_TESTING_GUIDE.md) | 10 min |
| Track progress | [WEBHOOK_INTEGRATION_CHECKLIST.md](WEBHOOK_INTEGRATION_CHECKLIST.md) | Ongoing |
| Fix an issue | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | 5-10 min |
| Understand package | [COMPLETE_PACKAGE_README.md](COMPLETE_PACKAGE_README.md) | 15 min |
| Run test | `test_webhooks.py` | 1 min |
| Deploy resources | `deploy-webhooks.sh` | 10 min |

---

## ✨ Key Features

✅ **Automated Deployment**
- One command deploys everything
- Bicep template for reproducibility
- Error checking built-in

✅ **Comprehensive Testing**
- Python script tests both webhooks
- Shows success/failure clearly
- Validates before going production

✅ **Enhanced Code**
- Better error handling
- Status indicators (✓/✗)
- Proper logging with timestamps

✅ **Complete Documentation**
- 2000+ lines of guides
- Step-by-step instructions
- Troubleshooting for 10 common issues
- Quick reference with examples

✅ **Production Ready**
- Proper timeout handling
- Async-friendly status codes
- Audit logging to Table Storage
- Security best practices

---

## 🎓 If You're New to Webhooks

**What is a webhook?**
- An HTTP POST request to a URL
- Triggered when something happens
- Sends data to the webhook endpoint
- Used to integrate different services

**How it works in this system**:
1. Incident created in your app
2. Agent analyzes incident
3. Agent sends HTTP POST to Logic Apps webhook URL
4. Logic Apps receives it and sends email
5. Agent sends HTTP POST to Data Factory webhook URL
6. Data Factory receives it and executes pipeline

**Response codes you'll see**:
- `200` = Success, processed synchronously
- `202` = Accepted, will process asynchronously
- `204` = No Content, success but no response body
- `401` = Unauthorized, check webhook URL signature
- `404` = Not Found, webhook endpoint doesn't exist
- `500` = Server Error, Logic Apps/Data Factory error

---

## 🚨 Important Notes

### Before You Start
- [ ] Check you have Azure subscription
- [ ] Have Azure Portal access
- [ ] Python 3.8+ installed locally
- [ ] `pip install -r requirements.txt` completed

### During Setup
- [ ] Save webhook URLs securely (.env is not committed to git)
- [ ] Don't share webhook URLs
- [ ] Verify URLs complete when copying (very long strings)
- [ ] Include the signature/code parameter at the end

### After Setup
- [ ] Monitor webhook execution in Azure Portal
- [ ] Check logs for errors
- [ ] Test with real incidents
- [ ] Set up alerts for webhook failures

---

## 📝 Customization Tips

### Add Email Recipients
In Logic Apps Designer, modify "Send an email" action to include CC/BCC fields.

### Add Slack Notifications
In Logic Apps Designer, add "Post message to Slack" action after email.

### Add Approval Step
In Data Factory, add approval workflow before fix execution.

### Customize Email Template
In Logic Apps Designer, modify email body to include custom incident details.

### Add More Audit Fields
In Table Storage insert actions, add more properties from incident payload.

---

## 📊 Success Criteria

You'll know it's working when:

- [ ] `test_webhooks.py` shows both webhooks with ✓
- [ ] Backend startup logs show webhooks are configured
- [ ] Create test incident via API
- [ ] Email is received from Logic Apps
- [ ] Entry appears in Table Storage audit log
- [ ] Data Factory pipeline execution shows in Azure Portal

---

## 🆘 Getting Help

### For specific issues:
→ Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) (covers 10 common issues)

### For setup questions:
→ Read [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md) (detailed instructions)

### For testing questions:
→ Check [WEBHOOK_TESTING_GUIDE.md](WEBHOOK_TESTING_GUIDE.md)

### For quick commands:
→ See [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

### For Azure resources:
→ Visit https://learn.microsoft.com/azure

---

## 🎉 Next Steps

### RIGHT NOW (Choose One):
1. **Fast Track**: Read [QUICK_REFERENCE.md](QUICK_REFERENCE.md) (5 min)
2. **Complete**: Read [AZURE_WEBHOOKS_SETUP.md](AZURE_WEBHOOKS_SETUP.md) (30 min)
3. **Comprehensive**: Read [COMPLETE_PACKAGE_README.md](COMPLETE_PACKAGE_README.md) (15 min)

### THEN:
- [ ] Deploy Azure resources
- [ ] Copy webhook URLs
- [ ] Update .env file
- [ ] Test with `test_webhooks.py`
- [ ] Verify end-to-end

### FINALLY:
- [ ] Set up monitoring
- [ ] Configure alerts
- [ ] Test with real incidents
- [ ] Document customizations

---

## 📞 Contact & Support

- **Microsoft Learn**: https://learn.microsoft.com/azure
- **Logic Apps Docs**: https://learn.microsoft.com/azure/logic-apps
- **Data Factory Docs**: https://learn.microsoft.com/azure/data-factory
- **Azure Support**: https://support.microsoft.com/azure

---

## 🎯 Your Next Move

**Pick ONE of these**:

👉 **I want to start RIGHT NOW**
```bash
# 1. Open this file
cat .azure/QUICK_REFERENCE.md

# 2. Follow the 5-step process
```

👉 **I want detailed instructions**
```bash
# 1. Open complete setup guide
cat .azure/AZURE_WEBHOOKS_SETUP.md

# 2. Follow Part 1-5
```

👉 **I want to understand everything**
```bash
# 1. Read package overview
cat .azure/COMPLETE_PACKAGE_README.md

# 2. Then read Quick Reference
cat .azure/QUICK_REFERENCE.md
```

---

**Ready?** Pick one of the three options above and keep reading! 

The whole integration takes about **30 minutes** from start to finish.

Good luck! 🚀

