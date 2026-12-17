"""Chapter 11 offline: a basket handle works only for its owner, and the order note is cleaned.
Book: Chapter 11, section 11.5
Run: python -m pytest -q tests/test_ch11.py
"""
import asyncio

from mcp import Client

from brackenfold import ownership, sanitize, server, store


def test_owner_check(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    who = ["alice"]
    monkeypatch.setattr(ownership, "caller", lambda: who[0])  # the token's sub, over HTTP

    async def views() -> list[bool]:
        async with Client(server.build()) as client:
            made = await client.call_tool("add_to_basket", {"sku": "LAV-HID", "quantity": 2})
            handle = {"basket_id": made.structured_content["basket_id"]}
            who[0] = "bram"
            bram = await client.call_tool("view_basket", handle)
            who[0] = "alice"
            return [bram.is_error, (await client.call_tool("view_basket", handle)).is_error]
    assert asyncio.run(views()) == [True, False]


def test_clean_note():
    assert sanitize.clean("ok\u200b\U000e0041\x1b[0m") == "ok[0m"  # zero width, a tag, ESC
    assert sanitize.clean("x" * 400).endswith("x [cut]")
