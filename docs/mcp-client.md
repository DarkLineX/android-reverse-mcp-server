# MCP Client Configuration

AndroidMcp currently runs as a stdio MCP server.

Example command from the repository root:

```powershell
cd server
python -m android_mcp
```

Example MCP client entry:

```json
{
  "mcpServers": {
    "android-mcp": {
      "command": "python",
      "args": ["-m", "android_mcp"],
      "cwd": "C:\\Users\\Administrator\\Desktop\\AndroidMcp\\server",
      "env": {
        "ANDROID_MCP_ADB": "adb",
        "ANDROID_MCP_DEVICE": "",
        "ANDROID_MCP_TIMEOUT": "10",
        "ANDROID_MCP_AUDIT": "1",
        "ANDROID_MCP_ALLOWED_PACKAGES": ""
      }
    }
  }
}
```

Set `ANDROID_MCP_DEVICE` when more than one Android device is attached.
Set `ANDROID_MCP_ALLOWED_PACKAGES` to a comma-separated package allowlist when you want to restrict App research tools.

Audit events are written to:

```text
artifacts/logs/audit.jsonl
```

The current machine used to scaffold this project does not have Python or ADB on PATH, so runtime verification must happen after those tools are installed.
