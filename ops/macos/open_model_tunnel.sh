#!/usr/bin/env bash
set -euo pipefail

SSH_HOST="${INTEROGEN_SSH_HOST:?Set INTEROGEN_SSH_HOST}"
SSH_USER="${INTEROGEN_SSH_USER:?Set INTEROGEN_SSH_USER}"
SSH_KEY="${INTEROGEN_SSH_KEY:?Set INTEROGEN_SSH_KEY}"
LOCAL_PORT="${INTEROGEN_LOCAL_MODEL_PORT:-18080}"
REMOTE_PORT="${INTEROGEN_REMOTE_MODEL_PORT:-18080}"

exec ssh \
  -i "$SSH_KEY" \
  -o IdentitiesOnly=yes \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  -o BatchMode=yes \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -N \
  -L "127.0.0.1:${LOCAL_PORT}:127.0.0.1:${REMOTE_PORT}" \
  "${SSH_USER}@${SSH_HOST}"
