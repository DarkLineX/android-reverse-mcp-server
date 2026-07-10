from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

from android_mcp.config import ServerConfig


class AuditLogger:
    def __init__(self, config: ServerConfig) -> None:
        self.config = config
        self.path = os.path.join(config.artifacts_dir, "logs", "audit.jsonl")

    def record(
        self,
        *,
        tool: str,
        arguments: dict[str, Any],
        result: dict[str, Any] | None = None,
        error: dict[str, Any] | None = None,
    ) -> None:
        if not self.config.audit_log_enabled:
            return
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tool": tool,
            "device_id": arguments.get("device_id"),
            "package": arguments.get("package"),
            "arguments": self._redact(arguments),
            "ok": bool(result.get("ok", True)) if result is not None else False,
            "error": error,
        }
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")))
            handle.write("\n")

    @staticmethod
    def _redact(value: Any) -> Any:
        if isinstance(value, dict):
            redacted = {}
            for key, item in value.items():
                if key.lower() in {"text", "password", "token", "secret"}:
                    redacted[key] = "<redacted>"
                else:
                    redacted[key] = AuditLogger._redact(item)
            return redacted
        if isinstance(value, list):
            return [AuditLogger._redact(item) for item in value]
        return value
