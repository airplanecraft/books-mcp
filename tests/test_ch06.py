"""Chapter 6 offline: tool names with prefixes, the loop with two calls in one reply, and its limit.
Book: Chapter 6, section 6.3
Run: python -m pytest -q tests/test_ch06.py
"""
import asyncio
import json

import pytest
from mcp import Client
from mcp.types import CallToolResult, TextContent

from brackenfold import server as shop, store
from host.adapter import RESULT_CHARS, result_text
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
    assert str(first_error(caught.value)) == "tool 'get_order' listed by 'brackenfold' and 'tarrowby'"



def test_model_facing_result_budget():
    def render(text="", structured=None, failed=False):
        return result_text(CallToolResult(content=[TextContent(type="text", text=text)],
                                          structuredContent=structured, isError=failed))

    exact = "猫" * RESULT_CHARS
    assert render(exact) == exact
    cut = render(exact, failed=True)
    assert len(cut) == RESULT_CHARS and cut.startswith("The tool failed: ")
    assert cut.endswith("[Text shortened by the host.]")

    rows = [{"part": '"cable"', "description": "x" * 800}] * 10
    for data in [rows, {"parts": rows}]:
        raw = render(structured=data)
        preview = json.loads(raw)
        assert len(raw) <= RESULT_CHARS and preview["partial"] and preview["total"] == 10
        assert 0 < len(preview["rows"]) < 10 and preview["rows"] == rows[:len(preview["rows"])]
    assert json.loads(render(structured={"parts": [exact]}))["rows"] == []
    assert "omitted_by_host" in json.loads(render(structured={"part": exact, "unit": "GBP"}))
    assert render("duplicate", {"part": "hose"}) == '{"part": "hose"}'


@pytest.mark.anyio
async def test_collision_keeps_first_server_routes(shop_db):
    box = Toolbox()
    async with Client(shop.build()) as one, Client(courier.build()) as two:
        await box.add("shop", one, prefix=False)
        before = (dict(box.routes), list(box.model_tools), dict(box.clients))
        with pytest.raises(ValueError, match="'shop' and 'courier'"):
            await box.add("courier", two, prefix=False)
        assert (box.routes, box.model_tools, box.clients) == before
        assert '"Harlow Road": 8' in await box.call("get_stock", {"sku": "LAV-HID"})
