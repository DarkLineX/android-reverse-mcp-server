from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AndroidDevice:
    device_id: str
    state: str
    transport_id: str | None = None

    def to_dict(self) -> dict:
        result = {
            "device_id": self.device_id,
            "state": self.state,
        }
        if self.transport_id:
            result["transport_id"] = self.transport_id
        return result
