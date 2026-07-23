[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string]$InstallRoot,
    [switch]$Foreground
)

$ErrorActionPreference = "Stop"
$configPath = Join-Path $InstallRoot "config\model-host.json"
if (-not (Test-Path $configPath)) {
    throw "Configuration not found: $configPath"
}

$config = Get-Content -Raw -Path $configPath | ConvertFrom-Json
$pidPath = Join-Path $InstallRoot "model-host.pid"
$stdoutPath = Join-Path $config.logsRoot "ollama.stdout.log"
$stderrPath = Join-Path $config.logsRoot "ollama.stderr.log"
$healthUrl = "http://$($config.bindHost):$($config.port)/api/version"

$env:OLLAMA_HOST = "$($config.bindHost):$($config.port)"
$env:OLLAMA_MODELS = $config.modelsRoot
$env:OLLAMA_CONTEXT_LENGTH = [string]$config.contextSize
$env:OLLAMA_NO_CLOUD = "1"
$env:OLLAMA_FLASH_ATTENTION = "1"
$env:TEMP = $config.cacheRoot
$env:TMP = $config.cacheRoot

if ($Foreground) {
    Get-Process -Name "ollama", "ollama app" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    $foregroundProcess = Start-Process -FilePath $config.serverPath -ArgumentList @("serve") -WorkingDirectory (Split-Path $config.serverPath) -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath -WindowStyle Hidden -PassThru
    $foregroundProcess.WaitForExit()
    exit $foregroundProcess.ExitCode
}

if (Test-Path $pidPath) {
    $existingPid = [int](Get-Content -Raw -Path $pidPath)
    $existingProcess = Get-Process -Id $existingPid -ErrorAction SilentlyContinue
    if ($existingProcess) {
        try {
            Invoke-RestMethod -Uri $healthUrl -TimeoutSec 3 | Out-Null
            Write-Host "Model host is already running with PID $existingPid."
            exit 0
        } catch {
            Stop-Process -Id $existingPid -Force -ErrorAction SilentlyContinue
        }
    }
}

Get-Process -Name "ollama", "ollama app" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue

$process = Start-Process -FilePath $config.serverPath -ArgumentList @("serve") -WorkingDirectory (Split-Path $config.serverPath) -RedirectStandardOutput $stdoutPath -RedirectStandardError $stderrPath -WindowStyle Hidden -PassThru
$process.Id | Set-Content -Path $pidPath -Encoding ASCII

$deadline = (Get-Date).AddMinutes(3)
do {
    Start-Sleep -Seconds 2
    if ($process.HasExited) {
        $tail = Get-Content -Path $stderrPath -Tail 60 -ErrorAction SilentlyContinue
        throw "Model host exited with code $($process.ExitCode).`n$($tail -join "`n")"
    }
    try {
        Invoke-RestMethod -Uri $healthUrl -TimeoutSec 3 | Out-Null
        Write-Host "Model host ready on http://$($config.bindHost):$($config.port) with PID $($process.Id)."
        exit 0
    } catch {
    }
} while ((Get-Date) -lt $deadline)

Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
throw "Model host did not become healthy before timeout. See $stderrPath."
