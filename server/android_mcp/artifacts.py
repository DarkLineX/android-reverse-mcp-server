from __future__ import annotations

import os
from datetime import datetime, timezone


def screenshot_path(artifacts_dir: str, device_id: str | None) -> tuple[str, str]:
    safe_device = (device_id or "default").replace(":", "_").replace("/", "_")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    directory = os.path.join(artifacts_dir, "screenshots", safe_device)
    os.makedirs(directory, exist_ok=True)
    filename = f"{timestamp}.png"
    return os.path.join(directory, filename), f"/sdcard/AndroidMcp/{filename}"
