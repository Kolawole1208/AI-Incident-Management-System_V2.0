# Azure Deployment Plan for incident-ai-system Project

## **Goal**
Deploy the AI Incident Management System to Azure with FastAPI backend on Container Apps, React frontend on Static Web App, and Microsoft Foundry agents for automated incident analysis and response.

## **Project Information**
AppName: incident-ai-system
- **Technology Stack**: FastAPI (Python) backend, React frontend
- **Application Type**: AI-powered incident management system with automated analysis and response
- **Containerization**: Backend and frontend have Dockerfiles ready for deployment
- **Dependencies**: PostgreSQL database, Redis cache, Microsoft Foundry agents, Azure Logic Apps, Microsoft Fabric
- **Hosting Recommendation**: Azure Container Apps for backend, Azure Static Web App for frontend

## **Azure Resources Architecture**
```mermaid
graph TD
    A[Azure Static Web App - Frontend] --> B[Azure Container Apps - Backend]
    B --> C[Azure Database for PostgreSQL]
    B --> D[Azure Cache for Redis]
    B --> E[Azure AI Foundry Project]
    E --> F[Microsoft Foundry Agents]
    F --> G[Azure Logic Apps]
    F --> H[Microsoft Fabric]
    B --> I[Azure Key Vault]
    B --> J[Application Insights]
    K[Azure Container Registry] --> B
```

Data flow:
- Frontend serves the React application and communicates with backend via HTTP API
- Backend processes incidents, stores data in PostgreSQL, caches in Redis
- Foundry agents monitor incidents and trigger automated responses via Logic Apps
- Fabric provides analytics and reporting capabilities
- All secrets managed through Key Vault with managed identity authentication

## **Recommended Azure Resources**

### Application incident-ai-system-backend
- Hosting Service Type: Azure Container Apps
- SKU: Consumption plan (auto-scaling, pay-per-use)
- Configuration:
  - language: python
  - dockerFilePath: backend/Dockerfile
  - dockerContext: backend
  - Environment Variables: ["DATABASE_URL", "REDIS_URL", "FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL_DEPLOYMENT_NAME", "LOGIC_APP_TRIGGER_URL", "FABRIC_PIPELINE_TRIGGER_URL", "AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_CLIENT_SECRET"]
- Dependencies Resource
  - Dependency Name: incident-db
  - SKU: Flexible Server (Burstable B1ms)
  - Service Type: Azure Database for PostgreSQL
  - Connection Type: system-identity
  - Environment Variables: ["DATABASE_URL"]

### Application incident-ai-system-frontend
- Hosting Service Type: Azure Static Web App
- SKU: Free tier
- Configuration:
  - language: javascript
  - buildCommand: npm run build
  - outputLocation: build
  - Environment Variables: ["REACT_APP_API_URL"]

### Recommended Supporting Services
- Azure AI Foundry Project: For hosting and managing AI agents
- Azure Logic Apps: For automated incident response workflows
- Microsoft Fabric: For analytics and reporting
- Application Insights: For monitoring and observability
- Log Analytics Workspace: Centralized logging for all services
- Azure Key Vault: For secure secret management
- Azure Container Registry: For storing container images
- Azure Cache for Redis: For caching and session management

### Recommended Security Configurations
- User managed identity: Assigned to Container Apps for accessing Key Vault and other Azure resources
- AcrPull role assignment: User managed identity has AcrPull role on Container Registry
- Key Vault access: Managed identity has Get and List secrets permissions
- Azure AI Foundry access: Managed identity has Cognitive Services User role
- Logic Apps access: Managed identity has Logic App Contributor role
- Fabric access: Managed identity has Fabric Contributor role

## **Execution Steps**
1. Provision Azure Infrastructure And Deploy the Application:
    1. Get IaC rules for containerapp, staticwebapp, postgresql, redis, keyvault, ai services
    2. Generate Bicep templates for all required Azure resources
    3. Pre-check: Validate generated Bicep files for syntax errors
    4. Run `azd up` to provision resources and deploy applications
    5. Verify deployment success and resource creation
    6. Check application logs to ensure services are running properly

2. Configure AI and Automation:
    1. Set up Microsoft Foundry project and deploy agents
    2. Configure Logic Apps workflows for automated responses
    3. Set up Fabric workspace and pipelines
    4. Test end-to-end incident processing flow

3. Summary:
    1. Document all deployed resources and configurations
    2. Create architecture diagram of provisioned resources