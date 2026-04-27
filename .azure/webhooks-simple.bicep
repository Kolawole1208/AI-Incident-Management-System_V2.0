// Simplified Bicep template for Incident Management Webhooks
// Creates Logic App with HTTP trigger and Storage Account for audit logs

@description('Azure region for resources')
param location string = resourceGroup().location

@description('Project name for resource naming')
param projectName string = 'incident-ai'

@description('Environment name (dev, test, prod)')
param environment string = 'dev'

// Variables for resource naming
var logicAppName = '${projectName}-alert-${environment}'
var storageAccountName = '${replace(projectName, '-', '')}sa${environment}${uniqueString(resourceGroup().id)}'
var tableStorageName = 'alerts'

// Storage Account - for audit logs
resource storageAccount 'Microsoft.Storage/storageAccounts@2022-09-01' = {
  name: storageAccountName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
  properties: {
    accessTier: 'Hot'
    minimumTlsVersion: 'TLS1_2'
  }
}

// Table Services
resource tableServices 'Microsoft.Storage/storageAccounts/tableServices@2022-09-01' = {
  parent: storageAccount
  name: 'default'
}

// Alert logs table
resource alertTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2022-09-01' = {
  parent: tableServices
  name: tableStorageName
}

// Logic App - HTTP webhook trigger
resource logicApp 'Microsoft.Logic/workflows@2019-05-01' = {
  name: logicAppName
  location: location
  properties: {
    state: 'Enabled'
    definition: {
      '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#'
      contentVersion: '1.0.0.0'
      triggers: {
        manual: {
          type: 'Request'
          kind: 'Http'
          inputs: {
            schema: {
              type: 'object'
              properties: {
                message: {
                  type: 'string'
                }
                type: {
                  type: 'string'
                }
              }
              required: ['message', 'type']
            }
          }
        }
      }
      actions: {
        Send_email_notification: {
          type: 'Response'
          inputs: {
            statusCode: 202
            body: {
              status: 'Alert received'
              timestamp: '@utcNow()'
            }
          }
        }
      }
    }
  }
}

// Outputs - webhook URLs and resource IDs
output logicAppName string = logicApp.name
output logicAppResourceId string = logicApp.id
output storageAccountName string = storageAccount.name
output storageAccountId string = storageAccount.id
output alertTableName string = alertTable.name
output deploymentInfo string = '''
===== WEBHOOK DEPLOYMENT COMPLETE =====

Logic Apps Created:
  Name: ${logicAppName}
  Resource ID: ${logicApp.id}
  
To get the webhook URL:
  1. Go to Azure Portal
  2. Navigate to: Logic Apps > ${logicAppName}
  3. Click "Workflow Designer"
  4. Click on the HTTP trigger at the top
  5. Copy the "HTTP POST URL"
  
Storage Account Created:
  Name: ${storageAccount.name}
  Table: ${alertTable.name}
  
Next Steps:
  1. Copy the HTTP POST URL from Logic App trigger
  2. Add it to backend/.env as LOGIC_APP_TRIGGER_URL
  3. Run: python .azure/test_webhooks.py --from-env
'''
