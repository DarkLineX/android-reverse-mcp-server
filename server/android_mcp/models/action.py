from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionResult:
    device_id: str | None
    action: str
    success: bool
    details: dict

    def to_dict(self) -> dict:
        return {
            "device_id": self.device_id,
            "action": self.action,
            "success": self.success,
            "details": self.details,
        }
