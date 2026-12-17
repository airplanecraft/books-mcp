"""Two settings every chapter uses: a value from the environment or .env, and the offline switch.
Book: Chapter 1, section 1.3
Run: python -m ch01.hello
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parent


# region: env-value
def env_value(name: str) -> str | None:
    """The environment wins; otherwise the line NAME=value in .env."""
    if os.environ.get(name):
        return os.environ[name]
    env_file = Path(os.environ.get("MCP_ENV_FILE", REPO / ".env"))
    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("=")
        if key.strip() == name and value.strip():
            return value.strip().strip('"').strip("'")
    return None
# endregion


# region: offline
def offline() -> bool:
    """OFFLINE=1 answers every model call from replay/, never from the model."""
    return os.environ.get("OFFLINE", "") == "1"
# endregion
