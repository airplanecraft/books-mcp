"""Run the protected shop and demo issuer on loopback, then connect the two-server client.
Book: Chapter 15, section 15.1
Run: python -m ch15.run_demo
"""
import asyncio
import os
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from pathlib import Path

from ch15.connected import main


def start(stack, module, port, env):
    def stop():
        child.terminate()
        child.wait(timeout=8)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))  # never use another process's service
    child = subprocess.Popen([sys.executable, "-m", module], env=env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stack.callback(stop)
    for _ in range(100):
        if child.poll() is not None:
            raise RuntimeError(f"{module} exited during startup")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                return
        except OSError:
            time.sleep(0.05)
    raise RuntimeError(f"{module} did not start")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        env = {**os.environ, "BRACKENFOLD_DB": str(Path(tmp) / "shop.db")}
        os.environ["TARROWBY_DB"] = str(Path(tmp) / "courier.db")
        start(stack, "authserver.issuer", 8790, env)
        start(stack, "brackenfold.auth", 8765, env)
        asyncio.run(main())
