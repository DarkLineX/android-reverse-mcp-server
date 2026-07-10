from __future__ import annotations

from android_mcp.tools.registry import ToolRegistry
from android_mcp.tools.schemas import package_schema
from android_mcp.transports.zygisk import ZygiskTransport


def register_research_tools(registry: ToolRegistry, zygisk: ZygiskTransport) -> None:
    _register_package_call(
        registry,
        zygisk,
        "android.app.get_package_info",
        "Read target package version, uid, paths and debuggable state.",
        "app.get_package_info",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.get_signature_info",
        "Read target package signing certificate metadata and digests.",
        "app.get_signature_info",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.get_manifest",
        "Read parsed target manifest summary.",
        "app.get_manifest",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_components",
        "List activities, services, receivers and providers.",
        "app.list_components",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_permissions",
        "List requested and granted permissions for the target package.",
        "app.list_permissions",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.get_processes",
        "List target package processes with pid, uid and SELinux context.",
        "app.get_processes",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.get_task_stack",
        "Read Activity/task stack lines related to the target package.",
        "app.get_task_stack",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_data_files",
        "List target app private data directory metadata.",
        "app.list_data_files",
        extra={
            "path": {
                "type": "string",
                "description": "Optional subpath under the package data directory.",
            },
            "max_depth": {
                "type": "integer",
                "minimum": 0,
                "maximum": 8,
                "default": 2,
            },
        },
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.read_file",
        "Read a small target package file through the Android-side policy layer.",
        "app.read_file",
        extra={
            "path": {
                "type": "string",
                "description": "Absolute path or package-relative path.",
            },
            "max_bytes": {
                "type": "integer",
                "minimum": 1,
                "maximum": 65536,
                "default": 8192,
            },
        },
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.hash_file",
        "Hash a target package file visible to the Zygisk service.",
        "app.hash_file",
        extra={
            "path": {
                "type": "string",
                "description": "Absolute path or package-relative path.",
            },
            "algorithm": {
                "type": "string",
                "enum": ["sha256", "sha1", "md5"],
                "default": "sha256",
            },
        },
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.describe_database",
        "Describe SQLite tables and indexes for an app database.",
        "app.describe_database",
        extra={
            "path": {
                "type": "string",
                "description": "Absolute path or package-relative database path.",
            },
        },
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_preferences",
        "List SharedPreferences files and keys for the target package.",
        "app.list_preferences",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_loaded_libraries",
        "List native libraries mapped into target package processes.",
        "app.list_loaded_libraries",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_fds",
        "List open file descriptors for target package processes.",
        "app.list_fds",
    )
    _register_package_call(
        registry,
        zygisk,
        "android.app.list_network_connections",
        "List network connections associated with target package processes.",
        "app.list_network_connections",
    )


def _register_package_call(
    registry: ToolRegistry,
    zygisk: ZygiskTransport,
    tool_name: str,
    description: str,
    method: str,
    *,
    extra: dict | None = None,
) -> None:
    def handler(args: dict) -> dict:
        zygisk.require_allowed_package(args)
        return zygisk.request(method, args, device_id=args.get("device_id"))

    registry.register(tool_name, description, package_schema(extra=extra), handler)
