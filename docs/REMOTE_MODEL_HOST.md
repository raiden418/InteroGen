# Remote Windows Model Host

This is optional development infrastructure for testing one replaceable parser backend. It is not
required to run InteroGen's rule-based engine and is not the project's product identity.

The development model host uses the native Windows build of Ollama with NVIDIA acceleration. The
installer automatically selects the writable NTFS fixed drive with the most free space and keeps
the runtime, model, cache, logs, configuration, and maintenance scripts below one
`interogen-model-host` directory.

The server binds to `127.0.0.1:18080` on Windows. It is intentionally unavailable directly over the LAN. Development clients reach its OpenAI-compatible API through an SSH tunnel.

## Deploy

```bash
export INTEROGEN_SSH_HOST="windows-host-or-ip"
export INTEROGEN_SSH_USER="windows-user"
export INTEROGEN_SSH_KEY="$HOME/.ssh/windows_ed25519"
./ops/macos/deploy_model_host.sh
```

The deployment is idempotent and downloads resume after interruption. Ollama is downloaded from a ModelScope mirror because GitHub release assets may be unreachable in some networks. The installer SHA-256 is pinned to the digest published by the official Ollama GitHub release. The GGUF model is also verified with SHA-256 before import.

## Connect

```bash
./ops/macos/open_model_tunnel.sh
curl http://127.0.0.1:18080/api/version
curl http://127.0.0.1:18080/v1/models
```

Use `http://127.0.0.1:18080/v1` as the OpenAI-compatible base URL and `ollama` as a placeholder API key while the tunnel is open. The model identifier is `interogen-qwen3:4b-q4`.

## Challenger model

The current development workstation also has `qwen3.5:9b` in the same D-drive Ollama model
store. To add or resume it on another configured host, run `ollama pull qwen3.5:9b` with
`OLLAMA_HOST` pointing at the loopback-only InteroGen server. Do not expose the server on the
LAN merely to simplify model installation.

The challengers may pass installation smoke tests while still failing structured-output or
boundary gates. Installation and JSON validity are not promotion evidence; use the frozen
protocol in `evaluation/model-comparison-v0.3.1.json`.

`gemma3:12b` is an optional cross-family control, not a default backend. Its weights stay in the
local Ollama store and are governed by the Gemma terms rather than this repository's Apache-2.0
license.

## Windows Layout

```text
<largest-drive>:\interogen-model-host\
  cache\
  config\model-host.json
  downloads\
  logs\
  models\
  runtime\ollama\
  scripts\
```

The scheduled task `InteroGenModelHost` starts the server when the installation user logs on. Ollama cloud access is disabled for this local development host.

## Remove

Run the installed `scripts\uninstall_model_host.ps1` as the installation user. Without `-Purge`, it removes the scheduled task and stops the process while preserving downloaded files. Add `-Purge` only when the entire installation directory should be deleted.
