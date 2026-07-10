from __future__ import annotations

EMPTY_OBJECT = {
    "type": "object",
    "properties": {},
    "additionalProperties": False,
}

DEVICE_OBJECT = {
    "type": "object",
    "properties": {
        "device_id": {
            "type": "string",
            "description": "ADB device serial. Defaults to ANDROID_MCP_DEVICE.",
        },
    },
    "additionalProperties": False,
}


def package_schema(*, extra: dict | None = None) -> dict:
    properties = {
        "device_id": {
            "type": "string",
            "description": "ADB device serial. Defaults to ANDROID_MCP_DEVICE.",
        },
        "package": {
            "type": "string",
            "description": "Target Android package name.",
        },
    }
    if extra:
        properties.update(extra)
    return {
        "type": "object",
        "required": ["package"],
        "properties": properties,
        "additionalProperties": False,
    }
