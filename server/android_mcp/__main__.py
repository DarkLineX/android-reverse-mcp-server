from __future__ import annotations

import sys

from .server import main as server_main
from .web import main as web_main


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in {"-h", "--help", "help"}:
        print("usage: android-mcp [web]")
        print("")
        print("Commands:")
        print("  web    Start the local WebUI")
        print("")
        print("Without a command, starts the stdio MCP server.")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "web":
        web_main()
    else:
        server_main()


if __name__ == "__main__":
    main()
