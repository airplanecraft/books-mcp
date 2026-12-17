"""Chapter 6 offline: tool names with prefixes, the loop with two calls in one reply, and its limit.
Book: Chapter 6, section 6.3
Run: python -m pytest -q tests/test_ch06.py
"""
import asyncio

import pytest
from mcp import Client

from brackenfold import server as shop, store
from host.loop import run_loop
from host.servers import Toolbox, first_error
from host.stand_in import FakeModel
from tarrowby import server as courier

TWO = {"tool_calls": [{"id": "c1", "name": "brackenfold__get_stock", "arguments": {"sku": "LAV-HID"}},
                      {"id": "c2", "name": "made_up", "arguments": {}}]}


async def host(prefix: bool, limit: int = 6) -> tuple[Toolbox, dict]:
    toolbox = Toolbox()
    async with Client(shop.build()) as one, Client(courier.build()) as two:
        await toolbox.add("brackenfold", one, prefix)
        await toolbox.add("tarrowby", two, prefix)
        return toolbox, await run_loop([], toolbox, step_limit=limit, feature="test")


def test_prefixes_and_the_loop(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    model = FakeModel([TWO, TWO, TWO, {"text": "done"}])  # the first TWO meets limit 1
    monkeypatch.setattr("host.loop.complete", lambda m, t, **k: model.complete(m, t))
    assert asyncio.run(host(True, limit=1))[1]["answer"] is None
    toolbox, done = asyncio.run(host(True))
    sent = model.calls[-1]["messages"]
    assert [m["tool_call_id"] for m in sent if m["role"] == "tool"] == ["c1", "c2"] * 2
    assert '"Harlow Road": 8' in sent[1]["content"] and done["answer"] == "done"
    assert sent[-1]["content"] == "There is no tool called 'made_up'." and len(toolbox.routes) == 12  # 6 at ch06, 11 at ch10
    with pytest.raises(Exception) as caught:  # the client wraps it in groups
        asyncio.run(host(False))
    assert str(first_error(caught.value)) == "two tools are called 'get_order'"

