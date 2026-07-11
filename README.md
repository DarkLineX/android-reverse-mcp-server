# Android Reverse MCP Server

AndroidMcp is a Zygisk-first MCP server for authorized Android security research.

It exposes Android device state, App metadata, process information and controlled automation to MCP-capable AI tools. The Android side targets rooted Magisk/Zygisk research devices; ADB is used for bootstrap, debugging and transport.

## Current status

- Python stdio MCP server scaffold.
- Zygisk transport abstraction.
- Magisk module skeleton with `androidmcpctl` helper.
- App research tools for package info, signatures, components, permissions, process state, data files, fd/library/network raw views.
- Audit logging and package allowlist support.
- Build scripts for Python, Kotlin service compile, Android NDK native compile and Magisk packaging.

## Build

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build-all.ps1
```

More details: [docs/build.md](docs/build.md)

## WebUI

```powershell
powershell -ExecutionPolicy Bypass -File scripts\webui.ps1
```

Default URL:

```text
http://127.0.0.1:8765
```

## Planning

The original planning document is kept in [READNE.md](READNE.md).
