# Build Notes

## Host requirements

- Python 3.11 or newer for the MCP server.
- Android platform tools for `adb`.
- A rooted Android test device with Magisk and Zygisk enabled.
- Android NDK for the native Zygisk library once native loading is wired.
- Kotlin compiler for the current service-layer compile check.

The build scripts load tools from `scripts/env.ps1`. You can override paths with:

```powershell
$env:ANDROID_MCP_PYTHON = "C:\Path\To\python.exe"
$env:ANDROID_SDK_ROOT = "C:\Path\To\Android\Sdk"
$env:ANDROID_NDK_HOME = "C:\Path\To\Android\Sdk\ndk\28.2.13676358"
$env:ANDROID_MCP_KOTLINC = "C:\Path\To\kotlinc.bat"
```

The scaffolded development machine has Python, ADB, CMake and NDK installed under `C:\Users\Administrator\AppData\Local`, and Kotlin under IntelliJ IDEA.

## Build all

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build-all.ps1
```

This runs:

- Python `compileall`
- Kotlin service compile
- Android NDK CMake native compile for `arm64-v8a`
- Magisk module packaging

## Package current Magisk module

```powershell
powershell -ExecutionPolicy Bypass -File scripts\package-magisk.ps1
```

Output:

```text
dist/AndroidMcp_APatch_Zygisk_<version>.zip
```

## Deploy to a test device

```powershell
$env:ANDROID_MCP_DEVICE = "your-device-serial"
powershell -ExecutionPolicy Bypass -File scripts\deploy-module.ps1
```

Then reboot the device.

## Smoke test after reboot

```powershell
powershell -ExecutionPolicy Bypass -File scripts\smoke-device.ps1 -Package com.example.target
```

The script checks ADB visibility, `androidmcpctl status`, capabilities, SELinux and one target package info query.

## WebUI smoke

```powershell
powershell -ExecutionPolicy Bypass -File scripts\webui.ps1
```

Open `http://127.0.0.1:8765`.

## Current limitation

The packaged module currently contains the shell control helper and service scripts.
The native Zygisk shared library is scaffolded but not compiled into `module/zygisk/*.so` yet.
