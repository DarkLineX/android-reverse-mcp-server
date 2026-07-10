from __future__ import annotations

from android_mcp.tools.registry import ToolRegistry
from android_mcp.tools.schemas import DEVICE_OBJECT
from android_mcp.transports.zygisk import ZygiskTransport


def register_zygisk_tools(registry: ToolRegistry, zygisk: ZygiskTransport) -> None:
    registry.register(
        "android.zygisk_status",
        "Return AndroidMcp Zygisk module, root and service status.",
        DEVICE_OBJECT,
        lambda args: zygisk.status(device_id=args.get("device_id")),
    )

    registry.register(
        "android.zygisk_get_capabilities",
        "Return capabilities exposed by the Android-side Zygisk service.",
        DEVICE_OBJECT,
        lambda args: zygisk.request(
            "zygisk.get_capabilities",
            {},
            device_id=args.get("device_id"),
        ),
    )

    registry.register(
        "android.zygisk_get_selinux",
        "Return SELinux state and relevant process contexts.",
        DEVICE_OBJECT,
        lambda args: zygisk.request(
            "zygisk.get_selinux",
            {},
            device_id=args.get("device_id"),
        ),
    )
