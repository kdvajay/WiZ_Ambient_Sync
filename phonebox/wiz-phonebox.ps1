param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("start", "stop")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
$configPath = Join-Path $env:LOCALAPPDATA "WiZAmbientSyncBeta\config.json"
if (-not (Test-Path -LiteralPath $configPath)) {
    throw "WiZ Ambient Sync has not created its config yet. Start the app once, then retry."
}

$config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
$token = $config.phonebox.token
if ([string]::IsNullOrWhiteSpace($token)) {
    throw "PhoneBox token is missing. Restart WiZ Ambient Sync to generate it."
}

$headers = @{ Authorization = "Bearer $token" }
$uri = "http://127.0.0.1:8767/api/$Action"
Invoke-RestMethod -Method Post -Uri $uri -Headers $headers -TimeoutSec 3 | Out-Null
