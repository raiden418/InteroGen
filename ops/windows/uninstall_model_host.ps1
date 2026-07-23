[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string]$InstallRoot,
    [string]$TaskName = "InteroGenModelHost",
    [switch]$Purge
)

$ErrorActionPreference = "Stop"
$pidPath = Join-Path $InstallRoot "model-host.pid"

Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue

if (Test-Path $pidPath) {
    $modelHostPid = [int](Get-Content -Raw -Path $pidPath)
    Stop-Process -Id $modelHostPid -Force -ErrorAction SilentlyContinue
    Remove-Item -Path $pidPath -Force -ErrorAction SilentlyContinue
}

Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

foreach ($name in @("OLLAMA_MODELS", "OLLAMA_HOST", "OLLAMA_CONTEXT_LENGTH", "OLLAMA_NO_CLOUD")) {
    [Environment]::SetEnvironmentVariable($name, $null, "User")
}

if ($Purge -and (Test-Path $InstallRoot)) {
    Get-ChildItem -Path (Join-Path $InstallRoot "runtime") -Filter "unins*.exe" -Recurse -ErrorAction SilentlyContinue |
        Select-Object -First 1 |
        ForEach-Object { Start-Process -FilePath $_.FullName -ArgumentList @("/VERYSILENT", "/NORESTART") -Wait }
    Remove-Item -Path $InstallRoot -Recurse -Force
    Write-Host "Removed $InstallRoot."
} else {
    Write-Host "Service removed. Runtime and model files remain in $InstallRoot."
}
