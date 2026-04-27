#!/bin/bash
# Deploy Azure Logic Apps and Data Factory webhooks for incident management

set -e

echo "🚀 Azure Webhook Infrastructure Deployment"
echo "==========================================="
echo ""

# Check prerequisites
if ! command -v az &> /dev/null; then
    echo "❌ Azure CLI is not installed. Please install it first."
    echo "   https://learn.microsoft.com/cli/azure/install-azure-cli"
    exit 1
fi

# Get subscription and resource group
echo "📍 Azure Configuration"
SUBSCRIPTION=$(az account show --query id -o tsv)
echo "   Subscription: $SUBSCRIPTION"

read -p "Enter Resource Group name: " RESOURCE_GROUP
read -p "Enter Region (e.g., eastus): " LOCATION
read -p "Enter Project Name (e.g., incident-ai): " PROJECT_NAME
read -p "Enter Environment (dev/staging/prod): " ENVIRONMENT

# Validate resource group exists
if ! az group exists --name "$RESOURCE_GROUP" --subscription "$SUBSCRIPTION" | grep -q true; then
    echo ""
    echo "❌ Resource group '$RESOURCE_GROUP' does not exist."
    echo "   Creating it now..."
    az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --subscription "$SUBSCRIPTION"
fi

echo ""
echo "🔨 Deploying Bicep template..."
echo "   Project: $PROJECT_NAME"
echo "   Environment: $ENVIRONMENT"
echo "   Region: $LOCATION"
echo "   Resource Group: $RESOURCE_GROUP"
echo ""

# Deploy Bicep template
DEPLOYMENT_NAME="${PROJECT_NAME}-webhooks-${ENVIRONMENT}-$(date +%s)"

az deployment group create \
    --name "$DEPLOYMENT_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --template-file .azure/webhooks.bicep \
    --parameters \
        location="$LOCATION" \
        projectName="$PROJECT_NAME" \
        environment="$ENVIRONMENT" \
    --subscription "$SUBSCRIPTION"

echo ""
echo "✅ Deployment Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Get Logic Apps Webhook URL:"
echo "   az logic workflow show --resource-group $RESOURCE_GROUP --name ${PROJECT_NAME}-alert-${ENVIRONMENT}"
echo ""
echo "2. Get Data Factory Webhook URL:"
echo "   - Open Azure Portal"
echo "   - Navigate to Data Factory: ${PROJECT_NAME}-fix-${ENVIRONMENT}"
echo "   - Create a Pipeline with Webhook trigger"
echo "   - Copy the webhook URL"
echo ""
echo "3. Update .env file with the webhook URLs"
echo ""
echo "4. Restart the backend server to apply the new webhook URLs"
