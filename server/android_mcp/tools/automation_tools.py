from __future__ import annotations

from android_mcp.tools.registry import ToolRegistry
from android_mcp.transports.adb import AdbBootstrapTransport


def register_automation_tools(
    registry: ToolRegistry,
    adb: AdbBootstrapTransport,
) -> None:
    registry.register(
        "android.tap",
        "Tap screen coordinates.",
        _tap_schema(),
        lambda args: _action(
            adb,
            "tap",
            f"input tap {int(args['x'])} {int(args['y'])}",
            args.get("device_id"),
        ),
    )
    registry.register(
        "android.swipe",
        "Swipe between screen coordinates.",
        _swipe_schema(),
        lambda args: _action(
            adb,
            "swipe",
            "input swipe "
            f"{int(args['x1'])} {int(args['y1'])} "
            f"{int(args['x2'])} {int(args['y2'])} "
            f"{int(args.get('duration_ms', 300))}",
            args.get("device_id"),
        ),
    )
    registry.register(
        "android.input_text",
        "Input text into the currently focused field.",
        _input_text_schema(),
        lambda args: _action(
            adb,
            "input_text",
            "input text " + _shell_quote(_input_escape(str(args["text"]))),
            args.get("device_id"),
        ),
    )
    registry.register(
        "android.press_key",
        "Send an Android keyevent by name or numeric keycode.",
        _press_key_schema(),
        lambda args: _action(
            adb,
            "press_key",
            "input keyevent " + _keycode(str(args["key"])),
            args.get("device_id"),
        ),
    )


def _action(
    adb: AdbBootstrapTransport,
    action: str,
    command: str,
    device_id: str | None,
) -> dict:
    result = adb.shell(command, device_id=device_id, check=False)
    return {
        "ok": result.returncode == 0,
        "device_id": device_id,
        "action": action,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode,
    }


def _input_escape(value: str) -> str:
    return value.replace("%", "%s").replace(" ", "%s")


def _shell_quote(value: str) -> str:
    return "'" + value.replace("'", "'\"'\"'") + "'"


def _keycode(key: str) -> str:
    aliases = {
        "back": "KEYCODE_BACK",
        "home": "KEYCODE_HOME",
        "enter": "KEYCODE_ENTER",
        "menu": "KEYCODE_MENU",
        "recent": "KEYCODE_APP_SWITCH",
        "power": "KEYCODE_POWER",
    }
    return aliases.get(key.lower(), key)


def _tap_schema() -> dict:
    return {
        "type": "object",
        "required": ["x", "y"],
        "properties": {
            "device_id": {"type": "string"},
            "x": {"type": "integer"},
            "y": {"type": "integer"},
        },
        "additionalProperties": False,
    }


def _swipe_schema() -> dict:
    return {
        "type": "object",
        "required": ["x1", "y1", "x2", "y2"],
        "properties": {
            "device_id": {"type": "string"},
            "x1": {"type": "integer"},
            "y1": {"type": "integer"},
            "x2": {"type": "integer"},
            "y2": {"type": "integer"},
            "duration_ms": {"type": "integer", "minimum": 0, "default": 300},
        },
        "additionalProperties": False,
    }


def _input_text_schema() -> dict:
    return {
        "type": "object",
        "required": ["text"],
        "properties": {
            "device_id": {"type": "string"},
            "text": {"type": "string"},
        },
        "additionalProperties": False,
    }


def _press_key_schema() -> dict:
    return {
        "type": "object",
        "required": ["key"],
        "properties": {
            "device_id": {"type": "string"},
            "key": {
                "type": "string",
                "description": "Key alias such as back/home/enter or Android keycode.",
            },
        },
        "additionalProperties": False,
    }
