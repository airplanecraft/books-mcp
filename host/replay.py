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


_seen: dict[tuple[str, str], int] = {}  # (save or load, key) -> times in this process


def _path(body: dict, kind: str) -> Path:
    """The n-th identical request in one process (repeated runs, chapter 4) gets key-n."""
    key = request_key(body)
    _seen[kind, key] = _seen.get((kind, key), 0) + 1
    suffix = "" if _seen[kind, key] == 1 else f"-{_seen[kind, key]}"
    folder = os.environ.get("MCP_CHAPTER", "misc")
    return replay_dir() / folder / f"{key}{suffix}.json"


def save(body: dict, response: dict) -> Path:
    """Keep a real reply (MCP_RECORD=1) next to the request that produced it."""
    path = _path(body, "save")
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {"request": body, "response": response}
    path.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _anywhere(path: Path) -> Path:
    """Without MCP_CHAPTER, look in every chapter's folder of replay/."""
    if path.exists() or "MCP_CHAPTER" in os.environ:
        return path
    found = sorted(replay_dir().glob(f"*/{path.name}"))
    return found[0] if found else path


def load(body: dict) -> dict:
    """The recorded reply for this exact request, or ReplayMissing."""
    path = _anywhere(_path(body, "load"))
    if not path.exists() and "-" in path.stem:  # asked more often than recorded
        path = _anywhere(path.with_name(path.stem.split("-")[0] + ".json"))
    if not path.exists():
        raise ReplayMissing(f"no recording for this request ({path.name}); run it once with a key")
    response = json.loads(path.read_text(encoding="utf-8"))["response"]
    if "error" in response:  # a refused request, recorded (chapter 6)
        from host.gateway import GatewayError
        raise GatewayError(response["error"])
    return response
