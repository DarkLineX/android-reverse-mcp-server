from __future__ import annotations

import json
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
    web_host: str
    web_port: int
    config_path: str

    @classmethod
    def from_env(cls) -> "ServerConfig":
        config_path = os.environ.get("ANDROID_MCP_CONFIG", "android_mcp_config.json")
        file_values = cls._read_config_file(config_path)
        return cls(
            adb_path=os.environ.get("ANDROID_MCP_ADB")
            or str(file_values.get("adb_path") or "adb"),
            default_device_id=os.environ.get("ANDROID_MCP_DEVICE")
            or file_values.get("default_device_id")
            or None,
            zygisk_socket_name=os.environ.get("ANDROID_MCP_ZYGISK_SOCKET")
            or str(file_values.get("zygisk_socket_name") or "android_mcp"),
            request_timeout_seconds=float(
                os.environ.get("ANDROID_MCP_TIMEOUT")
                or file_values.get("request_timeout_seconds")
                or "10",
            ),
            artifacts_dir=os.environ.get("ANDROID_MCP_ARTIFACTS")
            or str(file_values.get("artifacts_dir") or "artifacts"),
            audit_log_enabled=str(
                os.environ.get("ANDROID_MCP_AUDIT")
                or file_values.get("audit_log_enabled")
                or "1",
            )
            not in {"0", "false", "False"},
            allowed_packages=cls._package_tuple(
                os.environ.get("ANDROID_MCP_ALLOWED_PACKAGES")
                or file_values.get("allowed_packages")
                or "",
            ),
            web_host=os.environ.get("ANDROID_MCP_WEB_HOST")
            or str(file_values.get("web_host") or "127.0.0.1"),
            web_port=int(
                os.environ.get("ANDROID_MCP_WEB_PORT")
                or file_values.get("web_port")
                or "8765",
            ),
            config_path=config_path,
        )

    def public_dict(self) -> dict:
        return {
            "adb_path": self.adb_path,
            "default_device_id": self.default_device_id,
            "zygisk_socket_name": self.zygisk_socket_name,
            "request_timeout_seconds": self.request_timeout_seconds,
            "artifacts_dir": self.artifacts_dir,
            "audit_log_enabled": self.audit_log_enabled,
            "allowed_packages": list(self.allowed_packages),
            "web_host": self.web_host,
            "web_port": self.web_port,
            "config_path": self.config_path,
        }

    @staticmethod
    def write_config_file(path: str, values: dict) -> None:
        allowed_keys = {
            "adb_path",
            "default_device_id",
            "zygisk_socket_name",
            "request_timeout_seconds",
            "artifacts_dir",
            "audit_log_enabled",
            "allowed_packages",
            "web_host",
            "web_port",
        }
        filtered = {key: values[key] for key in allowed_keys if key in values}
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(filtered, handle, ensure_ascii=False, indent=2)
            handle.write("\n")

    @staticmethod
    def _read_config_file(path: str) -> dict:
        if not path or not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _package_tuple(value: object) -> tuple[str, ...]:
        if isinstance(value, list):
            return tuple(str(item).strip() for item in value if str(item).strip())
        return tuple(
            package.strip()
            for package in str(value).split(",")
            if package.strip()
        )
