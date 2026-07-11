from __future__ import annotations

import sys

from .server import main as server_main
from .web import main as web_main


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "web":
        web_main()
    else:
        server_main()


if __name__ == "__main__":
    main()
