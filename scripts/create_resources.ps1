<#
Recreate resources in target subscription/resource group.
Usage:
  pwsh -ExecutionPolicy Bypass -File scripts\create_resources.ps1 -TargetSubscription <id>
Or with defaults: runs with the subscription and RG shown in the script.

Notes:
- Azure OpenAI creation may require tenant approval and portal steps; the script will attempt to create the Cognitive Services (OpenAI) account but you may need to complete post-creation tasks in the Portal.
- Provide Logic App workflow JSON via -LogicWorkflowFile to redeploy the Logic workflow. If not provided, recreate the Logic App manually in the portal and paste its HTTP POST URL into backend/.env.
#>
param(
    [string]$TargetSubscription = "a5cacd3f-e988-4f9e-b276-a0a1f79f8c01",
    [string]$ResourceGroup = "Incident-MgtRg",
    [string]$Location = "northeurope",
    [string]$LogicWorkflowFile = ""
)

function ExecAz($cmd) {
    Write-Host "-> $cmd" -ForegroundColor Cyan
    $out = Invoke-Expression $cmd 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: command failed:" -ForegroundColor Red
        Write-Host $out
        return $null
    }
    return $out
}

# Ensure az is logged in and target subscription is reachable
$acct = ExecAz "az account show --subscription $TargetSubscription -o json"
if (-not $acct) { Write-Error "Cannot access target subscription $TargetSubscription. Ensure az login and subscription access."; exit 1 }

# Ensure resource group exists
$rgCheck = ExecAz "az group show --name $ResourceGroup --subscription $TargetSubscription -o json"
if (-not $rgCheck) {
    Write-Host "Creating resource group $ResourceGroup in $Location"
    ExecAz "az group create --name $ResourceGroup --location $Location --subscription $TargetSubscription -o json"
} else {
    Write-Host "Resource group $ResourceGroup already exists in subscription $TargetSubscription"
}

# 1) Storage account
$baseStorageName = "incidentaisa"
$storageName = $baseStorageName
$attempt = 0
while ($attempt -lt 10) {
    $check = az storage account check-name --name $storageName --query 'nameAvailable' -o tsv
    if ($check -eq 'true') { break }
    $attempt++
    $storageName = "$baseStorageName$([int](Get-Random -Minimum 100 -Maximum 9999))"
}
if ($check -ne 'true') {
    Write-Error "Unable to find an available storage account name after $attempt attempts. Choose a unique name and re-run."; exit 1
}
Write-Host "Creating Storage account: $storageName"
ExecAz "az storage account create --name $storageName --resource-group $ResourceGroup --location $Location --sku Standard_LRS --kind StorageV2 --subscription $TargetSubscription -o json"

# 2) Application Insights
$appInsightsName = "incident-mgt-monitor"
Write-Host "Creating Application Insights: $appInsightsName"
ExecAz "az monitor app-insights component create --app $appInsightsName --location $Location --resource-group $ResourceGroup --application-type web --subscription $TargetSubscription -o json"
$ai = ExecAz "az monitor app-insights component show --app $appInsightsName --resource-group $ResourceGroup --subscription $TargetSubscription -o json"
$aiConn = $null
try { $aiObj = $ai | ConvertFrom-Json; $aiConn = $aiObj.connectionString } catch { }

# 3) Cognitive Services / Azure OpenAI (may require approval)
$openaiName = "incident-mgtsystem001"
Write-Host "Attempting to create Cognitive Services (OpenAI) account: $openaiName"
$cs = ExecAz "az cognitiveservices account create --name $openaiName --resource-group $ResourceGroup --kind OpenAI --sku S0 --location $Location --yes --subscription $TargetSubscription -o json"
if ($cs) {
    Write-Host "Fetching keys for $openaiName"
    $keys = ExecAz "az cognitiveservices account keys list --name $openaiName --resource-group $ResourceGroup --subscription $TargetSubscription -o json"
    try { $keysObj = $keys | ConvertFrom-Json; $openaiKey = $keysObj.key1 } catch { $openaiKey = $null }
} else {
    Write-Warning "Cognitive Services creation failed or requires portal intervention. Create an Azure OpenAI/Cognitive Services account in the portal and set its name and key manually."
    $openaiKey = $null
}

# 4) Logic App workflow (optional)
if ($LogicWorkflowFile -and (Test-Path $LogicWorkflowFile)) {
    Write-Host "Deploying Logic workflow from $LogicWorkflowFile"
    ExecAz "az logic workflow create --resource-group $ResourceGroup --name IncidentMgtAlert_Handler --definition @\"$LogicWorkflowFile\" --location $Location --subscription $TargetSubscription -o json"
    Write-Host "If the workflow has an HTTP trigger, copy its callback URL from the portal or use az logic workflow show and look for properties." 
} else {
    Write-Host "No Logic workflow file provided. Recreate the workflow in the portal if needed and obtain the HTTP POST URL for the trigger."
}

# 5) Update backend/.env (backup then replace placeholders or append)
$envPath = Join-Path "..\backend" ".env"
$envPathFull = Resolve-Path -Path $envPath -ErrorAction SilentlyContinue
if (-not $envPathFull) { Write-Warning "backend/.env not found at $envPath. Please update your environment file manually." } else {
    $envFile = $envPathFull.Path
    Copy-Item $envFile "$envFile.bak" -Force
    $content = Get-Content $envFile -Raw
    if ($openaiKey) {
        $content = $content -replace 'AZURE_OPENAI_KEY=.*','AZURE_OPENAI_KEY=' + $openaiKey
    } else {
        $content = $content -replace 'AZURE_OPENAI_KEY=.*','AZURE_OPENAI_KEY='
    }
    $content = $content -replace 'AZURE_OPENAI_ENDPOINT=.*','AZURE_OPENAI_ENDPOINT=https://' + $openaiName + '.openai.azure.com/'
    $content = $content -replace 'AZURE_OPENAI_DEPLOYMENT=.*','AZURE_OPENAI_DEPLOYMENT=incident-agent-model'
    if ($aiConn) { $content = $content -replace 'APPLICATIONINSIGHTS_CONNECTION_STRING=.*','APPLICATIONINSIGHTS_CONNECTION_STRING=' + $aiConn }
    # write back
    Set-Content -Path $envFile -Value $content -Encoding UTF8
    Write-Host "Updated backend/.env and backed up original to backend/.env.bak"
}

# Summary
Write-Host "--- Summary ---" -ForegroundColor Green
Write-Host "Storage account:" $storageName
Write-Host "App Insights:" $appInsightsName
Write-Host "Cognitive Services (OpenAI):" $openaiName
if ($openaiKey) { Write-Host "OpenAI key retrieved and written to backend/.env" } else { Write-Host "OpenAI key not retrieved — obtain from portal and add to backend/.env" }
Write-Host "If you provided a Logic App workflow JSON it was deployed; otherwise recreate it in the portal and copy the trigger URL into backend/.env as LOGIC_APP_TRIGGER_URL"
Write-Host "Next steps:"
Write-Host " - In the portal, create the OpenAI model deployment named 'incident-agent-model' for your Cognitive Services/OpenAI account (may require tenant permission)."
Write-Host " - Verify Application Insights connection and update any monitoring settings."
Write-Host " - Restart your backend and run the test scripts: backend/test_openai_deployment.py and backend/test_telemetry.py"

Write-Host "Script finished. Review output for any errors." -ForegroundColor Cyan
