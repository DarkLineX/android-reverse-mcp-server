from __future__ import annotations


class AndroidMcpError(Exception):
    code = "android_mcp_error"

    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_result(self) -> dict:
        return {
            "ok": False,
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            },
        }


class ToolInputError(AndroidMcpError):
    code = "tool_input_error"


class AdbError(AndroidMcpError):
    code = "adb_error"


class ZygiskServiceError(AndroidMcpError):
    code = "zygisk_service_error"
