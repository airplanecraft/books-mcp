"""Start the installed shop with writable data outside the wheel.
Book: Chapter 14, section 14.1
Run: python -m brackenfold.launch
"""
import os
from pathlib import Path


# region: launch
def main() -> None:
    default = Path.home() / ".local" / "share" / "brackenfold" / "store.db"
    os.environ.setdefault("BRACKENFOLD_DB", str(default))
    from brackenfold import server

    server.main()
# endregion


if __name__ == "__main__":
    main()
