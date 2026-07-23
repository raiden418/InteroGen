#!/usr/bin/env bash
set -euo pipefail

SSH_HOST="${INTEROGEN_SSH_HOST:?Set INTEROGEN_SSH_HOST}"
SSH_USER="${INTEROGEN_SSH_USER:?Set INTEROGEN_SSH_USER}"
SSH_KEY="${INTEROGEN_SSH_KEY:?Set INTEROGEN_SSH_KEY}"
REMOTE_STAGE_SCP="C:/Users/${SSH_USER}/AppData/Local/Temp/InteroGenBootstrap"
REMOTE_STAGE_WIN="C:\\Users\\${SSH_USER}\\AppData\\Local\\Temp\\InteroGenBootstrap"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WINDOWS_DIR="$(cd "$SCRIPT_DIR/../windows" && pwd)"

SSH_OPTIONS=(
  -i "$SSH_KEY"
  -o IdentitiesOnly=yes
  -o PreferredAuthentications=publickey
  -o PasswordAuthentication=no
  -o BatchMode=yes
  -o ConnectTimeout=8
)

TARGET="${SSH_USER}@${SSH_HOST}"
INSTALL_DRIVE="$(ssh "${SSH_OPTIONS[@]}" "$TARGET" 'powershell -NoProfile -Command "$drive = Get-CimInstance Win32_LogicalDisk -Filter '\''DriveType=3'\'' | Where-Object { $_.FileSystem -eq '\''NTFS'\'' } | Sort-Object FreeSpace -Descending | Select-Object -First 1; Write-Output $drive.DeviceID"' | tr -d '\r')"
if [[ ! "$INSTALL_DRIVE" =~ ^[A-Z]:$ ]]; then
  echo "Could not determine the Windows installation drive: $INSTALL_DRIVE" >&2
  exit 1
fi
INSTALL_ROOT_WIN="${INSTALL_DRIVE}\\interogen-model-host"

ssh "${SSH_OPTIONS[@]}" "$TARGET" "powershell -NoProfile -Command \"New-Item -ItemType Directory -Force -Path '$REMOTE_STAGE_WIN' | Out-Null\""
scp "${SSH_OPTIONS[@]}" \
  "$WINDOWS_DIR/install_model_host.ps1" \
  "$WINDOWS_DIR/start_model_host.ps1" \
  "$WINDOWS_DIR/uninstall_model_host.ps1" \
  "$TARGET:$REMOTE_STAGE_SCP/"
ssh "${SSH_OPTIONS[@]}" "$TARGET" "powershell -NoProfile -ExecutionPolicy Bypass -File $REMOTE_STAGE_WIN\\install_model_host.ps1 -InstallRoot $INSTALL_ROOT_WIN"
