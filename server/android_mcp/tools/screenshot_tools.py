from __future__ import annotations

import os

from android_mcp.artifacts import screenshot_path
from android_mcp.config import ServerConfig
from android_mcp.errors import AdbError
from android_mcp.tools.registry import ToolRegistry
from android_mcp.tools.schemas import DEVICE_OBJECT
from android_mcp.transports.adb import AdbBootstrapTransport


def register_screenshot_tools(
    registry: ToolRegistry,
    adb: AdbBootstrapTransport,
    config: ServerConfig,
) -> None:
    registry.register(
        "android.take_screenshot",
        "Capture current Android screen and store it under artifacts/screenshots.",
        DEVICE_OBJECT,
        lambda args: _take_screenshot(adb, config, args.get("device_id")),
    )


def _take_screenshot(
    adb: AdbBootstrapTransport,
    config: ServerConfig,
    device_id: str | None,
) -> dict:
    local_path, remote_path = screenshot_path(config.artifacts_dir, device_id)
    adb.shell("mkdir -p /sdcard/AndroidMcp", device_id=device_id)
    adb.shell(f"screencap -p {remote_path}", device_id=device_id)
    result = adb.run(
        ["pull", remote_path, local_path],
        device_id=device_id,
        check=False,
        timeout=max(config.request_timeout_seconds, 20),
    )
    if result.returncode != 0 or not os.path.exists(local_path):
        raise AdbError(
            "Failed to pull screenshot from device",
            details={
                "remote_path": remote_path,
                "local_path": local_path,
                "stdout": result.stdout,
                "stderr": result.stderr,
            },
        )
    adb.shell(f"rm -f {remote_path}", device_id=device_id, check=False)
    return {
        "ok": True,
        "device_id": device_id,
        "image_path": os.path.abspath(local_path),
        "remote_path": remote_path,
    }
