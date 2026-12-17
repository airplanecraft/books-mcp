"""The usage ledger: one JSON line per model call, the price table, and the budget stop.
Book: Chapter 1, section 1.4
Run: python -m ch01.hello
"""
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

from common import REPO

# DeepSeek pricing page, read 2026-12-16: deepseek-flash is served by
# DeepSeek-V4.1-Flash-1214. US dollars per 1M tokens at the PEAK rate; off-peak
# is half. The ledger always bills the peak rate, so its total is an upper bound.
PRICE = {
    "flash": {"hit": 0.006, "miss": 0.3, "out": 1.2},
    "pro": {"hit": 0.044, "miss": 1.32, "out": 3.96},
}
_lock = threading.Lock()


class BudgetStop(RuntimeError):
    """The ledger has reached MCP_STOP_USD; no new model call starts."""


def usage_file() -> Path:
    return Path(os.environ.get("MCP_USAGE_FILE", REPO / ".state" / "usage.jsonl"))


# region: cost
def cost(model: str, prompt: int, cached: int, out: int) -> float:
    """Dollars for one call; a model the table does not know is billed as pro."""
    price = PRICE["flash"] if "flash" in model.lower() else PRICE["pro"]
    fresh = prompt - cached
    dollars = fresh * price["miss"] + cached * price["hit"] + out * price["out"]
    return dollars / 1e6
# endregion


def spent() -> float:
    """The total of every line in the ledger, in US dollars."""
    path = usage_file()
    if not path.exists():
        return 0.0
    lines = path.read_text(encoding="utf-8").splitlines()
    return sum(json.loads(line).get("usd", 0.0) for line in lines if line.strip())


# region: guard
def guard() -> None:
    """Refuse to start a call once the whole ledger reaches the stop line."""
    stop = float(os.environ.get("MCP_STOP_USD", "24"))
    total = spent()
    if total >= stop:
        raise BudgetStop(f"budget stop: ledger US${total:.4f} >= US${stop}")
# endregion


def record(row: dict) -> None:
    """Append one line; every attempt is written, failed ones with usd 0."""
    row = {"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}
    if os.environ.get("MCP_CHAPTER"):
        row["chapter"] = os.environ["MCP_CHAPTER"]
    path = usage_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with _lock, path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
