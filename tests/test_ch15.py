"""Check persistent courier bookings, a declined request and both capstone solutions.
Book: Chapter 15, section 15.5
Run: python -m pytest -q tests/test_ch15.py
"""
from pathlib import Path

import pytest
from mcp import Client

from ch15.handoff import decline
from solutions import ch15_ex1, ch15_ex2
from tarrowby.server import build


def test_retry_and_conflict(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TARROWBY_DB", str(tmp_path / "booking.db"))
    # solutions/ch15_ex1.py and solutions/ch15_ex2.py
    first, second, rows = ch15_ex1.check()
    assert ": scheduled" in first and ": already scheduled" in second and rows == 1
    assert ch15_ex2.check() == "2026-12-24"
    assert "different collection" in capsys.readouterr().out


@pytest.mark.anyio
async def test_decline_before_first_write(tmp_path, monkeypatch):
    db = tmp_path / "courier.db"
    monkeypatch.setenv("TARROWBY_DB", str(db))
    async with Client(build(), elicitation_callback=decline) as client:
        result = await client.call_tool("schedule_delivery", {
            "shop_order": "O-1031", "postcode": "BK2", "parcels": 1})
    assert result.content[0].text == "No collection booked: decline."
    assert not Path(db).exists()
