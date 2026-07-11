# WebUI

AndroidMcp includes a local WebUI for status and configuration.

Start it from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\webui.ps1
```

Default URL:

```text
http://127.0.0.1:8765
```

## Panels

- Devices: ADB-visible devices.
- Zygisk: AndroidMcp module/root/service status for the selected device.
- Configuration: ADB path, default device, allowlisted packages, artifacts directory, timeout and WebUI port.
- Tool Runner: direct MCP tool invocation with JSON arguments.
- Audit Log: recent `artifacts/logs/audit.jsonl` entries.

## Config file

The WebUI writes:

```text
server/android_mcp_config.json
```

Environment variables still override the saved file when present.
