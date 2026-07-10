from android_mcp.tools.registry import ToolRegistry


def test_registry_calls_registered_tool():
    registry = ToolRegistry()
    registry.register(
        "example.echo",
        "Echo arguments.",
        {"type": "object"},
        lambda args: {"ok": True, "args": args},
    )

    assert registry.call("example.echo", {"value": 1}) == {
        "ok": True,
        "args": {"value": 1},
    }
