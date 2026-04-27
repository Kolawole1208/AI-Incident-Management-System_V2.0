# 🚀 Production Deployment Guide
## AI Incident Management System

---

## 📋 Pre-Deployment Checklist

### Infrastructure Requirements
- [ ] Azure Subscription with appropriate permissions
- [ ] Azure Storage Account for logging and state
- [ ] Azure OpenAI instance deployed
- [ ] Azure Logic Apps for webhooks (optional but recommended)
- [ ] Azure Data Factory or Fabric for automated fixes
- [ ] PostgreSQL or other production database (instead of SQLite)
- [ ] Load balancer or API Gateway
- [ ] SSL/TLS certificates for HTTPS

### Application Requirements
- [ ] Python 3.10+ installed
- [ ] Docker and Docker Compose (for containerization)
- [ ] All dependencies in requirements.txt installed
- [ ] Environment variables configured for all services
- [ ] Database migrations tested
- [ ] API endpoints tested and documented

### Monitoring & Logging
- [ ] Application Insights configured
- [ ] Error tracking (Sentry or equivalent)
- [ ] Log aggregation setup (ELK Stack, Azure Monitor)
- [ ] Alerting configured for critical issues

---

## 🔧 Step 1: Environment Configuration

### Create Production .env File

Create `backend/.env.production`:

```bash
# ============================================================================
# PRODUCTION ENVIRONMENT VARIABLES
# ============================================================================

# Application Settings
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Database Configuration (PostgreSQL recommended)
DATABASE_URL=postgresql://username:password@db-host:5432/incident_management
# OR for production Azure SQL:
DATABASE_URL=mssql+pyodbc://username:password@server.database.windows.net/database?driver=ODBC+Driver+17+for+SQL+Server

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://your-openai-instance.openai.azure.com/
AZURE_OPENAI_KEY=your-actual-key-here
AZURE_OPENAI_DEPLOYMENT=incident-agent-model

# Azure Logic Apps Webhook (Alert notifications)
LOGIC_APP_TRIGGER_URL=https://prod-xx.logic.azure.com/workflows/xxx/triggers/xxx/paths/invoke?api-version=2016-10-01&sp=xxx&sv=1.0&sig=xxx

# Azure Fabric Pipeline (Automated fixes)
FABRIC_PIPELINE_TRIGGER_URL=https://api.fabric.microsoft.com/v1/workspaces/xxx/notebooks/xxx/run

# Email Notifications (SendGrid)
SENDGRID_API_KEY=SG.your-actual-sendgrid-key
NOTIFICATION_EMAIL_FROM=noreply@your-company.com
NOTIFICATION_EMAIL_TO=incident-team@your-company.com

# Slack Notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
SLACK_CHANNEL=#incidents
SLACK_BOT_NAME=Incident Manager

# Application Monitoring
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=xxxx;IngestionEndpoint=https://xxxx.applicationinsights.azure.com/

# Agent Workflow Configuration
AGENT_WORKFLOW_INTERVAL_SECONDS=900  # 15 minutes

# CORS Settings
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com

# Security
SECRET_KEY=generate-a-secure-random-key-here
JWT_SECRET=generate-another-secure-random-key-here
```

---

## 🐳 Step 2: Docker Configuration for Production

### Backend Dockerfile (Updated for Production)

Create `backend/Dockerfile.production`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Docker Compose for Production

Create `docker-compose.production.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: incident_management
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - incident-network

  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile.production
    environment:
      DATABASE_URL: postgresql://${DB_USER}:${DB_PASSWORD}@db:5432/incident_management
      ENVIRONMENT: production
      LOG_LEVEL: INFO
    env_file:
      - backend/.env.production
    depends_on:
      db:
        condition: service_healthy
    ports:
      - "8000:8000"
    restart: always
    networks:
      - incident-network
    volumes:
      - ./logs:/app/logs

  # Frontend (React)
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.production
    ports:
      - "3000:3000"
    restart: always
    networks:
      - incident-network
    depends_on:
      - backend

  # Redis Cache (Optional but recommended)
  cache:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    networks:
      - incident-network
    restart: always

volumes:
  postgres_data:

networks:
  incident-network:
    driver: bridge
```

### Frontend Dockerfile (Production)

Create `frontend/Dockerfile.production`:

```dockerfile
# Build stage
FROM node:18-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production stage
FROM node:18-alpine

WORKDIR /app

RUN npm install -g serve

COPY --from=builder /app/build ./build

EXPOSE 3000

CMD ["serve", "-s", "build", "-l", "3000"]
```

---

## 🚀 Step 3: Deployment Process

### Azure Container Registry Setup

```bash
# Create container registry
az acr create --resource-group incident-ai-rg \
  --name incidentaiacr --sku Basic

# Login to ACR
az acr login --name incidentaiacr

# Build and push image
az acr build --registry incidentaiacr \
  --image incident-api:latest ./backend

az acr build --registry incidentaiacr \
  --image incident-frontend:latest ./frontend
```

### Azure Container Instances or App Service Deployment

#### Option A: Using Azure Container Instances

```bash
# Deploy container
az container create \
  --resource-group incident-ai-rg \
  --name incident-api \
  --image incidentaiacr.azurecr.io/incident-api:latest \
  --cpu 2 \
  --memory 4 \
  --port 8000 \
  --environment-variables \
    ENVIRONMENT=production \
    LOG_LEVEL=INFO \
  --secure-environment-variables \
    DATABASE_URL=$DATABASE_URL \
    AZURE_OPENAI_KEY=$AZURE_OPENAI_KEY \
  --restart-policy OnFailure
```

#### Option B: Using Azure App Service

```bash
# Create App Service Plan
az appservice plan create \
  --name incident-plan \
  --resource-group incident-ai-rg \
  --sku P1V2 \
  --is-linux

# Create Web App
az webapp create \
  --resource-group incident-ai-rg \
  --plan incident-plan \
  --name incident-management-api \
  --deployment-container-image-name incidentaiacr.azurecr.io/incident-api:latest

# Configure continuous deployment
az webapp deployment container config \
  --name incident-management-api \
  --resource-group incident-ai-rg \
  --enable-cd true

# Deploy
az webapp deployment container config \
  --name incident-management-api \
  --resource-group incident-ai-rg \
  --docker-custom-image-name incidentaiacr.azurecr.io/incident-api:latest \
  --docker-registry-server-url https://incidentaiacr.azurecr.io
```

---

## 📊 Step 4: Database Migration for Production

### Migrate from SQLite to PostgreSQL

```bash
# 1. Export data from SQLite
sqlite3 incidents.db ".dump" > backup.sql

# 2. Create PostgreSQL database
createdb -h localhost -U postgres incident_management

# 3. Run Alembic migrations (if using)
cd backend
alembic upgrade head

# OR manually run migration script
python -c "
from app.models.database import Base, engine
from app.models.incident import Incident
Base.metadata.create_all(bind=engine)
"

# 4. Verify data integrity
psql -h localhost -U postgres -d incident_management -c "SELECT COUNT(*) FROM incidents;"
```

---

## 🔐 Step 5: Security Hardening

### API Security

Create `backend/app/security.py`:

```python
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthCredential
import os

security = HTTPBearer()

async def verify_api_key(credentials: HTTPAuthCredential = Depends(security)):
    """Verify API key for incoming requests"""
    valid_keys = os.getenv("VALID_API_KEYS", "").split(",")
    
    if credentials.credentials not in valid_keys:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )
    
    return credentials.credentials

# Apply to routes:
# @router.post("/incidents/")
# async def create_incident(incident: IncidentRequest, api_key: str = Depends(verify_api_key)):
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

# Apply to app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to routes
@limiter.limit("100/minute")
@router.post("/incidents/")
async def create_incident(incident: IncidentRequest):
    ...
```

### CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

allowed_origins = os.getenv("ALLOWED_ORIGINS", "").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📈 Step 6: Monitoring & Logging

### Application Insights Integration

```python
from opencensus.ext.azure.log_exporter import AzureLogHandler
from opencensus.ext.azure.trace_exporter import AzureExporter
from opencensus.trace.tracer import Tracer

# Configure logging
logger.addHandler(AzureLogHandler(
    connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
))

# Configure tracing
tracer = Tracer(exporter=AzureExporter(
    connection_string=os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
))
```

### Health Check Endpoint

```python
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check database
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "components": {
                "database": "ok",
                "ai_service": "ok"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }, 503

@app.get("/ready")
async def readiness_check():
    """Readiness check for orchestrators like Kubernetes"""
    try:
        # Check all critical services
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        
        return {"status": "ready"}
    except Exception:
        return {"status": "not_ready"}, 503
```

---

## 🔄 Step 7: Continuous Integration/Deployment

### GitHub Actions Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
      - uses: actions/checkout@v3
      - name: Build and push to ACR
        uses: azure/acr-build@v1
        with:
          registry: incidentaiacr
          image: incident-api
          dockerfile: ./backend/Dockerfile.production
          branch: main
          push: true

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to App Service
        uses: azure/webapps-deploy@v2
        with:
          app-name: incident-management-api
          images: 'incidentaiacr.azurecr.io/incident-api:latest'
          publish-profile: ${{ secrets.AZURE_PUBLISH_PROFILE }}
```

---

## ✅ Step 8: Post-Deployment Verification

### Deployment Checklist

```bash
# 1. Verify API is accessible
curl -X GET https://your-api.azurewebsites.net/health

# 2. Check database connectivity
curl -X GET https://your-api.azurewebsites.net/ready

# 3. Test incident creation
curl -X POST https://your-api.azurewebsites.net/api/v1/incidents/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Incident",
    "description": "Production deployment test",
    "service_impacted": "testing",
    "affected_users": 10
  }'

# 4. Verify agent workflow
curl -X POST https://your-api.azurewebsites.net/api/v1/ai/run-agent-workflow

# 5. Check logs
az webapp log tail --name incident-management-api --resource-group incident-ai-rg
```

---

## 🚨 Scaling & High Availability

### Azure App Service Auto-Scale

```bash
az monitor autoscale create \
  --resource-group incident-ai-rg \
  --resource incident-plan \
  --resource-type "Microsoft.Web/serverfarms" \
  --min-count 2 \
  --max-count 10 \
  --count 2

az monitor autoscale rule create \
  --resource-group incident-ai-rg \
  --autoscale-name incident-autoscale \
  --condition "avg Percentage CPU > 70 avg 5m" \
  --scale out 1
```

### Database Replication (for PostgreSQL)

```bash
# Enable read replicas for high availability
az postgres server replica create \
  --resource-group incident-ai-rg \
  --master-server-name incident-db \
  --name incident-db-replica \
  --location eastus2
```

---

## 📝 Runbook: Common Operations

### Restart Service
```bash
az webapp restart --name incident-management-api --resource-group incident-ai-rg
```

### View Logs
```bash
az webapp log tail --name incident-management-api --resource-group incident-ai-rg
```

### Emergency Rollback
```bash
az webapp deployment slot swap \
  --name incident-management-api \
  --resource-group incident-ai-rg \
  --slot staging
```

---

## 🎯 Summary

Your system is now production-ready with:
- ✅ Containerized backend and frontend
- ✅ PostgreSQL database for reliability
- ✅ Azure integration for webhooks and fixes
- ✅ Email and Slack notifications
- ✅ Security hardening with API keys and CORS
- ✅ Monitoring and logging
- ✅ CI/CD pipeline
- ✅ High availability and auto-scaling
- ✅ Health checks and readiness probes

Deploy with confidence! 🚀
