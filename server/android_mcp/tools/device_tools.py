from __future__ import annotations

from android_mcp.tools.registry import ToolRegistry
from android_mcp.tools.schemas import DEVICE_OBJECT, EMPTY_OBJECT
from android_mcp.transports.adb import AdbBootstrapTransport


def register_device_tools(registry: ToolRegistry, adb: AdbBootstrapTransport) -> None:
    registry.register(
        "android.list_devices",
        "List Android devices visible through ADB.",
        EMPTY_OBJECT,
        lambda args: {
            "ok": True,
            "devices": [device.to_dict() for device in adb.list_devices()],
        },
    )

    registry.register(
        "android.get_device_info",
        "Read basic Android device properties through ADB.",
        DEVICE_OBJECT,
        lambda args: _device_info(adb, args.get("device_id")),
    )

    registry.register(
        "android.get_foreground_app",
        "Read current foreground package/activity using dumpsys.",
        DEVICE_OBJECT,
        lambda args: _foreground_app(adb, args.get("device_id")),
    )


def _device_info(adb: AdbBootstrapTransport, device_id: str | None) -> dict:
    props = {
        "manufacturer": "ro.product.manufacturer",
        "brand": "ro.product.brand",
        "model": "ro.product.model",
        "device": "ro.product.device",
        "android_version": "ro.build.version.release",
        "sdk": "ro.build.version.sdk",
        "fingerprint": "ro.build.fingerprint",
    }
    values = {
        key: adb.shell(f"getprop {prop}", device_id=device_id).stdout
        for key, prop in props.items()
    }
    wm_size = adb.shell("wm size", device_id=device_id, check=False).stdout
    wm_density = adb.shell("wm density", device_id=device_id, check=False).stdout
    values["screen"] = {"wm_size": wm_size, "wm_density": wm_density}
    return {"ok": True, "device_id": device_id, "device": values}


def _foreground_app(adb: AdbBootstrapTransport, device_id: str | None) -> dict:
    output = adb.shell(
        "dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'",
        device_id=device_id,
        check=False,
    ).stdout
    return {
        "ok": True,
        "device_id": device_id,
        "raw": output,
        "parser": "dumpsys_window_focus_raw_v1",
    }
