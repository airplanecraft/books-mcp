"""Exercise 12.2: a test for place_order's decline branch, through chapter 12's in-memory client.
Book: Chapter 12, section 12.10
Run: python -m pytest -q solutions/ch12_ex2.py
"""
import pytest

from tests.conftest import isolated, shop_db  # noqa: F401 (fixtures)
from tests.test_ch12 import ORDER, client  # noqa: F401 (its form answer is decline)


@pytest.mark.anyio
async def test_decline_places_nothing(client):
    said = await client.call_tool("place_order", {**ORDER, "order_key": "DE-1"})
    assert said.content[0].text == "No order placed: the customer chose decline."
