param(
    [switch]$Rebuild,
    [int]$TimeoutSec = 180
)

$ErrorActionPreference = 'Stop'

function Test-Http200 {
    param(
        [Parameter(Mandatory = $true)][string]$Url,
        [Parameter(Mandatory = $true)][int]$TimeoutSec,
        [Parameter(Mandatory = $true)][string]$Name
    )

    $start = Get-Date
    while (((Get-Date) - $start).TotalSeconds -lt $TimeoutSec) {
        try {
            $code = & ..\.venv310\Scripts\python.exe -c "import requests; r=requests.get('$Url', timeout=10); print(r.status_code)"
            if (($code | Select-Object -Last 1).ToString().Trim() -eq '200') {
                Write-Host "[OK] $Name is healthy at $Url"
                return
            }
        }
        catch {
        }
        Start-Sleep -Seconds 3
    }

    throw "[FAIL] $Name health check timed out at $Url"
}

Write-Host "[INFO] Validating compose files..."
docker compose -f ..\docker-compose.yml config -q | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "[FAIL] docker-compose.yml validation failed"
}
docker compose -f ..\docker-compose.prod.yml config -q | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "[FAIL] docker-compose.prod.yml validation failed"
}
Write-Host "[OK] Compose validation passed"

Write-Host "[INFO] Starting production stack..."
if ($Rebuild) {
    docker compose -f ..\docker-compose.prod.yml up -d --build
}
else {
    docker compose -f ..\docker-compose.prod.yml up -d
}
if ($LASTEXITCODE -ne 0) {
    throw "[FAIL] Failed to start production stack with docker compose"
}

Write-Host "[INFO] Waiting for services to become healthy..."
Test-Http200 -Url 'http://127.0.0.1:8000/' -TimeoutSec $TimeoutSec -Name 'Backend API'
Test-Http200 -Url 'http://127.0.0.1/' -TimeoutSec $TimeoutSec -Name 'Frontend'

Write-Host "[INFO] Checking model mode..."
& ..\.venv310\Scripts\python.exe -c "import requests; r=requests.get('http://127.0.0.1:8000/api/model-info', timeout=15); d=r.json(); print('status', r.status_code); print('mock_mode', d.get('mock_mode')); print('model_name', d.get('model_name'));"

Write-Host "[SUCCESS] Production runbook completed."
Write-Host "[TIP] To stop stack: docker compose -f ..\\docker-compose.prod.yml down"
