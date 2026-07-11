from __future__ import annotations

import json
from typing import Any

from android_mcp.config import ServerConfig
from android_mcp.errors import ToolInputError, ZygiskServiceError
from android_mcp.transports.adb import AdbBootstrapTransport


class ZygiskTransport:
    """Transport to the Android-side privileged service.

    The first implementation intentionally uses an adb shell helper command as
    the control plane. The Android-side module can later swap this for a local
    socket without changing MCP tools.
    """

    def __init__(self, config: ServerConfig, adb: AdbBootstrapTransport) -> None:
        self.config = config
        self.adb = adb

    def request(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        device_id: str | None = None,
    ) -> dict[str, Any]:
        resolved_device = device_id or self.config.default_device_id
        payload = json.dumps(
            {"method": method, "params": params or {}},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        inner = (
            "ANDROID_MCP_REQUEST="
            + self._shell_quote(payload)
            + " /data/adb/modules/androidmcp/bin/androidmcpctl request"
        )
        command = "su -c " + self._shell_quote(inner)
        result = self.adb.shell(command, device_id=resolved_device, check=False)
        if result.returncode != 0:
            raise ZygiskServiceError(
                "AndroidMcp Zygisk service request failed",
                details={
                    "method": method,
                    "device_id": resolved_device,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "returncode": result.returncode,
                },
            )
        try:
            decoded = json.loads(result.stdout or "{}")
        except json.JSONDecodeError as exc:
            raise ZygiskServiceError(
                "AndroidMcp Zygisk service returned invalid JSON",
                details={"stdout": result.stdout, "method": method},
            ) from exc
        if not isinstance(decoded, dict):
            raise ZygiskServiceError(
                "AndroidMcp Zygisk service returned a non-object response",
                details={"response": decoded},
            )
        return decoded

    def status(self, *, device_id: str | None = None) -> dict[str, Any]:
        resolved_device = device_id or self.config.default_device_id
        root = self.adb.shell("su -c id", device_id=resolved_device, check=False)
        module = self.adb.shell(
            "su -c "
            + self._shell_quote(
                "test -d /data/adb/modules/androidmcp && echo present || echo missing",
            ),
            device_id=resolved_device,
            check=False,
        )
        service = self.adb.shell(
            "su -c "
            + self._shell_quote(
                "test -S /dev/socket/android_mcp && echo running || echo unknown",
            ),
            device_id=resolved_device,
            check=False,
        )
        return {
            "ok": True,
            "device_id": resolved_device,
            "zygisk": {
                "module_present": module.stdout.strip() == "present",
                "service_state": service.stdout.strip() or "unknown",
                "root_available": root.returncode == 0,
                "root_identity": root.stdout,
                "transport": "adb_shell_helper",
            },
        }

    @staticmethod
    def required_package(args: dict[str, Any]) -> str:
        package_name = str(args.get("package") or "").strip()
        if not package_name:
            raise ToolInputError("Missing required argument: package")
        return package_name

    def require_allowed_package(self, args: dict[str, Any]) -> str:
        package_name = self.required_package(args)
        if self.config.allowed_packages and package_name not in self.config.allowed_packages:
            raise ToolInputError(
                "Package is not in ANDROID_MCP_ALLOWED_PACKAGES",
                details={
                    "package": package_name,
                    "allowed_packages": list(self.config.allowed_packages),
                },
            )
        return package_name

    @staticmethod
    def _shell_quote(value: str) -> str:
        return "'" + value.replace("'", "'\"'\"'") + "'"
