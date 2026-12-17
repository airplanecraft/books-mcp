"""Offline replay: a recorded model reply is found again by the request that asked for it.
Book: Chapter 1, section 1.6
Run: python -m ch01.hello
"""
import hashlib
import json
import os
from pathlib import Path

from common import REPO


class ReplayMissing(LookupError):
    """OFFLINE=1, but no recording matches this request; the model is never called instead."""


def replay_dir() -> Path:
    return Path(os.environ.get("MCP_REPLAY_DIR", REPO / "replay"))


# region: request-key
def request_key(body: dict) -> str:
    """The same request body gives the same key: keys sorted, no spaces."""
    text = json.dumps(body, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
# endregion


def _path(body: dict) -> Path:
    folder = os.environ.get("MCP_CHAPTER", "misc")
    return replay_dir() / folder / f"{request_key(body)}.json"


def save(body: dict, response: dict) -> Path:
    """Keep a real reply (MCP_RECORD=1) next to the request that produced it."""
    path = _path(body)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {"request": body, "response": response}
    path.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def load(body: dict) -> dict:
    """The recorded reply for this exact request, or ReplayMissing."""
    path = _path(body)
    if not path.exists() and "MCP_CHAPTER" not in os.environ:
        found = sorted(replay_dir().glob(f"*/{path.name}"))  # any chapter's folder
        path = found[0] if found else path
    if not path.exists():
        raise ReplayMissing(f"no recording for this request ({path.name}); run it once with a key")
    return json.loads(path.read_text(encoding="utf-8"))["response"]
