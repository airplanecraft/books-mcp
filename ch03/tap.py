"""Sits on the pipes between a client and a stdio server and logs every line that passes.
Book: Chapter 3, section 3.5
Run: python -m ch03.tap ch02.server
"""
import subprocess
import sys
import threading
from pathlib import Path

# region: tap
LOG = Path(".state/wire.log")  # relative to the folder you run from


def copy(source, target, mark: str, log) -> None:
    """Pass each line on unchanged, and write it to the log after a mark."""
    for line in source:  # ① one MCP message per line
        log.write(f"{mark} {line}")
        log.flush()
        target.write(line)
        target.flush()
    target.close()


def main(module: str) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as log:
        child = subprocess.Popen([sys.executable, "-m", module], text=True,
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        down = threading.Thread(target=copy,
                                args=(sys.stdin, child.stdin, ">>>", log))  # ②
        down.start()
        copy(child.stdout, sys.stdout, "<<<", log)  # ③
        child.wait()
# endregion


if __name__ == "__main__":
    main(sys.argv[1])
