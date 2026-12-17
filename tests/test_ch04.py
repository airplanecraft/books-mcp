"""Chapter 4 runs with no network: the four tools, both kinds of error, repeated requests in replay.
Book: Chapter 4, section 4.1
Run: python -m pytest -q tests/test_ch04.py
"""
import subprocess
import sys
from pathlib import Path

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from brackenfold import reservations, store, tools
from host import replay
from tests.conftest import recorded_with

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def shop(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")  # a fresh fictional shop


def run(*args: str) -> str:
    done = subprocess.run([sys.executable, "-m", *args], cwd=REPO, env={"PATH": "", "OFFLINE": "1"},
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_catalogue_tools(shop):
    assert [p["sku"] for p in tools.search_plants("lav")] == ["LAV-HID", "LAV-MUN"]
    assert tools.get_stock("LAV-HID")["units"] == {"Harlow Road": 8, "Millbeck": 2}
    with pytest.raises(ToolError, match="Use search_plants"):
        tools.get_stock("NOPE")


def test_reserve_then_look_up(shop):
    order = reservations.reserve_item("LAV-HID", "Harlow Road", 2, "Cora Carrow")
    assert order["order_id"] == "O-1009" and order["status"] == "reserved"
    assert tools.get_stock("LAV-HID")["units"]["Harlow Road"] == 6
    assert reservations.get_order("O-1009")["customer"] == "Cora Carrow"
    with pytest.raises(ToolError, match="Only 2 of LAV-HID at Millbeck"):
        reservations.reserve_item("LAV-HID", "Millbeck", 5, "Cora Carrow")


def test_structured_and_naive():
    out = run("ch04.try_tools")
    assert "structured: {'sku': 'LAV-HID', 'name': \"Lavender 'Hidcote'\"" in out
    assert "structured: None" in out


def test_two_kinds_of_error():
    out = run("ch04.two_errors")
    assert '"error": {"code": -32602' in out
    assert '"text": "Unknown tool: cancel_order"' in out
    assert '"text": "Error executing tool get_stock", "type": "text"' in out


def test_repeated_requests_replay_in_order(isolated):
    body = {"model": "deepseek-flash", "messages": [{"role": "user", "content": "same"}]}
    for n in range(3):
        replay.save(body, {"n": n})
    assert [replay.load(body)["n"] for _ in range(4)] == [0, 1, 2, 0]


@recorded_with(4, "ch04")  # chapter 7 adds a fifth tool to the shop
def test_compare_replays_offline():
    out = run("ch04.compare_descriptions")
    assert "model calls: 160" in out and "right runs: v1" in out
