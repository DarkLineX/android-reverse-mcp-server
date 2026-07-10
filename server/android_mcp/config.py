from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ServerConfig:
    adb_path: str
    default_device_id: str | None
    zygisk_socket_name: str
    request_timeout_seconds: float
    artifacts_dir: str
    audit_log_enabled: bool
    allowed_packages: tuple[str, ...]

    @classmethod
    def from_env(cls) -> "ServerConfig":
        return cls(
            adb_path=os.environ.get("ANDROID_MCP_ADB", "adb"),
            default_device_id=os.environ.get("ANDROID_MCP_DEVICE") or None,
            zygisk_socket_name=os.environ.get(
                "ANDROID_MCP_ZYGISK_SOCKET",
                "android_mcp",
            ),
            request_timeout_seconds=float(
                os.environ.get("ANDROID_MCP_TIMEOUT", "10"),
            ),
            artifacts_dir=os.environ.get("ANDROID_MCP_ARTIFACTS", "artifacts"),
            audit_log_enabled=os.environ.get("ANDROID_MCP_AUDIT", "1") != "0",
            allowed_packages=tuple(
                package.strip()
                for package in os.environ.get("ANDROID_MCP_ALLOWED_PACKAGES", "").split(",")
                if package.strip()
            ),
        )
