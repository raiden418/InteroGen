[CmdletBinding()]
param(
    [string]$InstallRoot,
    [int]$Port = 18080,
    [int]$ContextSize = 8192,
    [string]$TaskName = "InteroGenModelHost"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

if (-not $InstallRoot) {
    $largestDrive = Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
        Where-Object { $_.FileSystem -eq "NTFS" } |
        Sort-Object FreeSpace -Descending |
        Select-Object -First 1
    if (-not $largestDrive) {
        throw "No writable NTFS fixed drive was found."
    }
    $InstallRoot = "$($largestDrive.DeviceID)\interogen-model-host"
}

$ollamaVersion = "v0.32.1"
$ollamaSetupName = "OllamaSetup-$ollamaVersion.exe"
$ollamaSetupSha256 = "2f53afab45547896e66b2879174ee78bb1f079f4a20b0858e0e377da0c3631f0"
$ollamaSetupUrl = "https://modelscope.cn/models/Lixiang/ollama-release/resolve/$ollamaVersion/OllamaSetup.exe"
$modelFileName = "Qwen3-4B-Q4_K_M.gguf"
$modelSha256 = "ab27b9bfa375a178d6cba48f3ad892b94b7739659dcc7aae8058ce0ffed6b328"
$modelUrl = "https://modelscope.cn/models/ggml-org/Qwen3-4B-GGUF/resolve/master/$modelFileName"
$modelId = "interogen-qwen3:4b-q4"

$runtimeRoot = Join-Path $InstallRoot "runtime\ollama"
$modelsRoot = Join-Path $InstallRoot "models\ollama"
$sourceModelsRoot = Join-Path $InstallRoot "models\source"
$downloadsRoot = Join-Path $InstallRoot "downloads"
$cacheRoot = Join-Path $InstallRoot "cache"
$logsRoot = Join-Path $InstallRoot "logs"
$configRoot = Join-Path $InstallRoot "config"
$scriptsRoot = Join-Path $InstallRoot "scripts"

foreach ($path in @($InstallRoot, $runtimeRoot, $modelsRoot, $sourceModelsRoot, $downloadsRoot, $cacheRoot, $logsRoot, $configRoot, $scriptsRoot)) {
    New-Item -ItemType Directory -Path $path -Force | Out-Null
}

function Get-VerifiedFile {
    param(
        [Parameter(Mandatory)] [string]$Url,
        [Parameter(Mandatory)] [string]$Destination,
        [Parameter(Mandatory)] [string]$Sha256
    )

    if (Test-Path $Destination) {
        $currentHash = (Get-FileHash -Algorithm SHA256 -Path $Destination).Hash.ToLowerInvariant()
        if ($currentHash -eq $Sha256.ToLowerInvariant()) {
            Write-Host "Verified existing file: $Destination"
            return
        }
    }

    Write-Host "Downloading: $Url"
    & curl.exe --ssl-no-revoke --fail --location --retry 8 --retry-delay 5 --continue-at - --output $Destination $Url
    if ($LASTEXITCODE -ne 0) {
        throw "Download failed with exit code ${LASTEXITCODE}: $Url"
    }

    $downloadedHash = (Get-FileHash -Algorithm SHA256 -Path $Destination).Hash.ToLowerInvariant()
    if ($downloadedHash -ne $Sha256.ToLowerInvariant()) {
        throw "SHA256 mismatch for $Destination. Expected $Sha256, got $downloadedHash."
    }
}

$setupPath = Join-Path $downloadsRoot $ollamaSetupName
$sourceModelPath = Join-Path $sourceModelsRoot $modelFileName
Get-VerifiedFile -Url $ollamaSetupUrl -Destination $setupPath -Sha256 $ollamaSetupSha256

$ollamaPath = Get-ChildItem -Path $runtimeRoot -Filter "ollama.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $ollamaPath) {
    $setupArguments = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/DIR=`"$runtimeRoot`"")
    $setupProcess = Start-Process -FilePath $setupPath -ArgumentList $setupArguments -Wait -PassThru
    if ($setupProcess.ExitCode -ne 0) {
        throw "Ollama installer failed with exit code $($setupProcess.ExitCode)."
    }
    $ollamaPath = Get-ChildItem -Path $runtimeRoot -Filter "ollama.exe" -Recurse | Select-Object -First 1
}
if (-not $ollamaPath) {
    throw "ollama.exe was not found below $runtimeRoot."
}

Get-Process -Name "ollama", "ollama app" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Remove-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "Ollama" -ErrorAction SilentlyContinue

[Environment]::SetEnvironmentVariable("OLLAMA_MODELS", $modelsRoot, "User")
[Environment]::SetEnvironmentVariable("OLLAMA_HOST", "127.0.0.1:$Port", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_CONTEXT_LENGTH", [string]$ContextSize, "User")
[Environment]::SetEnvironmentVariable("OLLAMA_NO_CLOUD", "1", "User")

Copy-Item -Path (Join-Path $PSScriptRoot "start_model_host.ps1") -Destination $scriptsRoot -Force
Copy-Item -Path (Join-Path $PSScriptRoot "uninstall_model_host.ps1") -Destination $scriptsRoot -Force

$config = [ordered]@{
    installRoot = $InstallRoot
    serverPath = $ollamaPath.FullName
    modelId = $modelId
    sourceModelPath = $sourceModelPath
    modelSource = $modelUrl
    modelSha256 = $modelSha256
    bindHost = "127.0.0.1"
    port = $Port
    contextSize = $ContextSize
    modelsRoot = $modelsRoot
    cacheRoot = $cacheRoot
    logsRoot = $logsRoot
    runtime = "ollama"
    runtimeVersion = $ollamaVersion
    installedAt = (Get-Date).ToString("o")
}
$configPath = Join-Path $configRoot "model-host.json"
$config | ConvertTo-Json | Set-Content -Path $configPath -Encoding UTF8

$startScript = Join-Path $scriptsRoot "start_model_host.ps1"
$currentIdentity = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$taskArguments = "-NoProfile -ExecutionPolicy Bypass -File `"$startScript`" -InstallRoot `"$InstallRoot`" -Foreground"
$taskAction = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $taskArguments
$taskTrigger = New-ScheduledTaskTrigger -AtLogOn -User $currentIdentity
$taskPrincipal = New-ScheduledTaskPrincipal -UserId $currentIdentity -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName $TaskName -Action $taskAction -Trigger $taskTrigger -Principal $taskPrincipal -Description "InteroGen local model host" -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
$healthUrl = "http://127.0.0.1:$Port/api/version"
$healthDeadline = (Get-Date).AddMinutes(3)
do {
    Start-Sleep -Seconds 2
    try {
        Invoke-RestMethod -Uri $healthUrl -TimeoutSec 3 | Out-Null
        $modelHostReady = $true
    } catch {
        $modelHostReady = $false
    }
} while (-not $modelHostReady -and (Get-Date) -lt $healthDeadline)
if (-not $modelHostReady) {
    throw "Scheduled model host did not become healthy before timeout."
}
Write-Host "Model host ready on http://127.0.0.1:$Port."

Get-VerifiedFile -Url $modelUrl -Destination $sourceModelPath -Sha256 $modelSha256

$modelDefinitionPath = Join-Path $configRoot "Modelfile"
$ollamaModelSource = $sourceModelPath.Replace("\", "/")
@(
    "FROM $ollamaModelSource",
    "PARAMETER num_ctx $ContextSize"
) | Set-Content -Path $modelDefinitionPath -Encoding ASCII

$env:OLLAMA_HOST = "127.0.0.1:$Port"
$env:OLLAMA_MODELS = $modelsRoot
& $ollamaPath.FullName create $modelId -f $modelDefinitionPath
if ($LASTEXITCODE -ne 0) {
    throw "Ollama failed to import $modelId."
}

$summary = [ordered]@{
    status = "installed"
    installRoot = $InstallRoot
    runtime = "Ollama $ollamaVersion"
    model = $modelId
    endpoint = "http://127.0.0.1:$Port/v1"
    taskName = $TaskName
    configPath = $configPath
}
$summary | ConvertTo-Json
