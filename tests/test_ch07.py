"""Chapter 7 offline: the host asks before writes, the form answers place_order, and a replay orders once.
Book: Chapter 7, section 7.7
Run: python -m pytest -q tests/test_ch07.py
"""
import asyncio

from mcp import Client
from mcp.types import ElicitResult

from brackenfold import server as shop, store
from host.confirm import AskFirst
from host.elicit_ui import terminal_form
from ch07.rounds import ARGS


async def session(said) -> list[str]:
    toolbox = AskFirst(lambda prompt: next(said), {"get_stock"})
    async with Client(shop.build(), elicitation_callback=terminal_form("shop", toolbox.ask)) as client:
        await toolbox.add("shop", client, prefix=False)
        assert list(toolbox.routes["place_order"][1].input_schema["properties"]) == list(ARGS)
        seen = [await toolbox.call("place_order", ARGS) for _ in range(2)]
        first = await client.session.call_tool("place_order", ARGS, allow_input_required=True)
        answers = {key: ElicitResult(action="accept", content={"deliver_on": "2026-12-22"})
                   for key in first.input_requests}
        for _ in range(2):  # the same state and answers, sent twice
            done = await client.session.call_tool("place_order", ARGS, input_responses=answers,
                                                  request_state=first.request_state)
        return seen + [done.content[0].text, await toolbox.call("get_stock", {"sku": "LAV-HID"})]


def test_ask_first_form_and_replay(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    no, yes, replayed, stock = asyncio.run(session(iter(["n", "y", "accept", "2026-12-22"])))
    assert no == "The person said no; the tool did not run."
    assert yes.startswith('{"result": "Order O-1009 placed: 3 x LAV-HID')
    assert replayed == "Already placed: order key AF-1 is order O-1009." and '"Harlow Road": 5' in stock
