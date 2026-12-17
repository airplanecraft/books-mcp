"""Every test runs offline and alone: its own ledger, replay folder and settings, no key, no sleeping.
Book: Chapter 1, section 1.6
Run: python -m pytest -q
"""
import asyncio

import pytest

SETTINGS = ["OFFLINE", "MCP_MODEL", "MCP_RECORD", "MCP_CHAPTER", "MCP_STOP_USD", "DEEPSEEK_API_KEY"]


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    for name in SETTINGS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("MCP_USAGE_FILE", str(tmp_path / "usage.jsonl"))
    monkeypatch.setenv("MCP_REPLAY_DIR", str(tmp_path / "replay"))
    monkeypatch.setenv("MCP_ENV_FILE", str(tmp_path / "no.env"))
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    return tmp_path


@pytest.fixture
def shop_db(tmp_path, monkeypatch):  # chapter 12: a fresh fictional shop for one test
    monkeypatch.setattr("brackenfold.store.DB", tmp_path / "store.db")


def shop_tools() -> int:
    """How many tools the shop's server has on this commit (9 from chapter 10 on)."""
    from brackenfold import server
    return len(asyncio.run(server.build().list_tools()))


def recorded_with(tools: int, tag: str):
    """Skip a replay recorded when the shop had another number of tools: run it at its tag."""
    return pytest.mark.skipif(shop_tools() != tools, reason=f"recorded at tag {tag}; git checkout {tag}")
