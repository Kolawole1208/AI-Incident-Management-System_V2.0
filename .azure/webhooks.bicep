// Bicep template for Incident Management System Azure integrations
// Deploy Logic Apps and Data Factory for webhook-based incident handling

param location string = resourceGroup().location
param projectName string = 'incident-ai'
param environment string = 'dev'

// Variables
var logicAppName = '${projectName}-alert-${environment}'
var dataFactoryName = '${projectName}-fix-${environment}'
var storageAccountName = '${replace(projectName, '-', '')}sa${environment}'
var tableStorageName = 'IncidentAlerts'

// Storage Account for Table Storage
resource storageAccount 'Microsoft.Storage/storageAccounts@2022-09-01' = {
  name: storageAccountName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
  properties: {
    accessTier: 'Hot'
  }
}

// Table Storage
resource tableServices 'Microsoft.Storage/storageAccounts/tableServices@2022-09-01' = {
  parent: storageAccount
  name: 'default'
}

resource alertTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2022-09-01' = {
  parent: tableServices
  name: tableStorageName
}

// Managed Identity for Logic App
resource logicAppIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${logicAppName}-identity'
  location: location
}

// Logic App for Alert Webhook
resource logicApp 'Microsoft.Logic/workflows@2019-05-01' = {
  name: logicAppName
  location: location
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${logicAppIdentity.id}': {}
    }
  }
  properties: {
    definition: {
      '$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#'
      contentVersion: '1.0.0.0'
      triggers: {
        HTTP_webhook: {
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
            }
          }
        }
      }
      actions: {
        Initialize_timestamp: {
          runAfter: {}
          type: 'InitializeVariable'
          inputs: {
            variables: [
              {
                name: 'timestamp'
                type: 'string'
                value: '@{utcNow()}'
              }
            ]
          }
        }
        Log_to_Table_Storage: {
          runAfter: {
            Initialize_timestamp: [
              'Succeeded'
            ]
          }
          type: 'ApiConnection'
          inputs: {
            host: {
              connection: {
                name: 'azuretable'
              }
            }
            method: 'post'
            path: '/Tables/@{encodeURIComponent(\'${tableStorageName}\')}/entities'
            body: {
              'PartitionKey': 'IncidentAlert'
              'RowKey': '@{variables(\'timestamp\')}'
              'Message': '@{triggerBody()?[\'message\']}'
              'Type': '@{triggerBody()?[\'type\']}'
              'Timestamp': '@{variables(\'timestamp\')}'
            }
          }
        }
        Return_Success: {
          runAfter: {
            Log_to_Table_Storage: [
              'Succeeded'
            ]
          }
          type: 'Response'
          inputs: {
            statusCode: 200
            body: {
              status: 'Alert received and logged'
              timestamp: '@{variables(\'timestamp\')}'
            }
          }
        }
      }
      outputs: {}
    }
  }
}

// Data Factory for Fix Pipeline
resource dataFactory 'Microsoft.DataFactory/factories@2018-06-01' = {
  name: dataFactoryName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    publicNetworkAccess: 'Enabled'
    globalParameters: {}
  }
}

// Integration Runtime for Data Factory
resource integrationRuntime 'Microsoft.DataFactory/factories/integrationruntimes@2018-06-01' = {
  parent: dataFactory
  name: 'AutoResolveIntegrationRuntime'
  properties: {
    type: 'Managed'
    managedIntegrationRuntimeProperties: {
      computeProperties: {
        location: location
        nodeSize: 'Standard_D2_v3'
        numberOfNodes: 1
      }
    }
  }
}

// Outputs
output logicAppName string = logicApp.name
output logicAppResourceId string = logicApp.id
output dataFactoryName string = dataFactory.name
output dataFactoryResourceId string = dataFactory.id
output storageAccountName string = storageAccount.name
output storageAccountId string = storageAccount.id
output webhookDescription string = '''
Logic App created: ${logicAppName}
- Trigger endpoint: Available via Logic App's "When a HTTP request is received" trigger
- Copy the HTTP POST URL from the Logic App trigger

Data Factory created: ${dataFactoryName}
- Configure webhooks via Data Factory UI
- Add a Pipeline with Webhook trigger for fix execution

Storage Account created: ${storageAccount.name}
- Table created: ${tableStorageName}
- Used for storing alert history
'''
