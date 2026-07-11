from __future__ import annotations

import json
import sys
import traceback
from typing import Any

from android_mcp import __version__
from android_mcp.audit import AuditLogger
from android_mcp.config import ServerConfig
from android_mcp.errors import AndroidMcpError
from android_mcp.tools import ToolRegistry
from android_mcp.tools.automation_tools import register_automation_tools
from android_mcp.tools.device_tools import register_device_tools
from android_mcp.tools.research_tools import register_research_tools
from android_mcp.tools.screenshot_tools import register_screenshot_tools
from android_mcp.tools.zygisk_tools import register_zygisk_tools
from android_mcp.transports.adb import AdbBootstrapTransport
from android_mcp.transports.zygisk import ZygiskTransport


class AndroidMcpServer:
    def __init__(self, config: ServerConfig) -> None:
        self.config = config
        self.adb = AdbBootstrapTransport(config)
        self.zygisk = ZygiskTransport(config, self.adb)
        self.audit = AuditLogger(config)
        self.registry = ToolRegistry()
        register_device_tools(self.registry, self.adb)
        register_screenshot_tools(self.registry, self.adb, config)
        register_automation_tools(self.registry, self.adb)
        register_zygisk_tools(self.registry, self.zygisk)
        register_research_tools(self.registry, self.zygisk)

    def handle(self, message: dict[str, Any]) -> dict[str, Any] | None:
        method = message.get("method")
        request_id = message.get("id")

        if method == "notifications/initialized":
            return None

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "AndroidMcp", "version": __version__},
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.registry.list_tools()}
            elif method == "tools/call":
                params = message.get("params") or {}
                tool_name = str(params.get("name"))
                arguments = params.get("arguments") or {}
                tool_result = self.registry.call(
                    tool_name,
                    arguments,
                )
                self.audit.record(
                    tool=tool_name,
                    arguments=arguments,
                    result=tool_result,
                )
                result = {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(
                                tool_result,
                                ensure_ascii=False,
                                indent=2,
                            ),
                        },
                    ],
                    "isError": not tool_result.get("ok", True),
                }
            else:
                return self._error(request_id, -32601, f"Unknown method: {method}")
            return {"jsonrpc": "2.0", "id": request_id, "result": result}
        except AndroidMcpError as exc:
            params = message.get("params") or {}
            self.audit.record(
                tool=str(params.get("name", method)),
                arguments=params.get("arguments") or {},
                error=exc.to_result().get("error"),
            )
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(
                                exc.to_result(),
                                ensure_ascii=False,
                                indent=2,
                            ),
                        },
                    ],
                    "isError": True,
                },
            }
        except Exception as exc:  # pragma: no cover - last-resort MCP safety net
            traceback.print_exc(file=sys.stderr)
            return self._error(request_id, -32603, str(exc))

    @staticmethod
    def _error(request_id: Any, code: int, message: str) -> dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": code, "message": message},
        }

    def serve_stdio(self) -> None:
        for line in sys.stdin:
            if not line.strip():
                continue
            response = self.handle(json.loads(line))
            if response is None:
                continue
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


def main() -> None:
    AndroidMcpServer(ServerConfig.from_env()).serve_stdio()
