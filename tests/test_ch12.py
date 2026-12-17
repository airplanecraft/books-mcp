"""Chapter 12: the in-memory client, a contract test, a snapshot test, and the host tested offline.
Book: Chapter 12, section 12.2
Run: python -m pytest -v tests/test_ch12.py
"""
import json
import os
from pathlib import Path

import pytest
import yaml
from mcp import Client
from mcp.types import ElicitResult

from brackenfold import server as shop
from host.confirm import AskFirst
from host.loop import run_loop
from host.stand_in import FakeModel

HERE = Path(__file__).resolve().parent
ORDER = {"sku": "LAV-HID", "store": "Millbeck", "quantity": 1, "customer": "alice"}


# region: client
async def decline(context, params) -> ElicitResult:  # the person says no
    return ElicitResult(action="decline")


@pytest.fixture
async def client(shop_db):
    async with Client(shop.build(), raise_exceptions=True,  # ①
                      elicitation_callback=decline) as c:  # ②
        yield c  # ③ a new connection for every test
# endregion


# region: contract
@pytest.mark.anyio
async def test_contract(client):
    promised = yaml.safe_load((HERE / "contract.yaml").read_text())["tools"]
    tools = (await client.list_tools()).tools
    assert sorted(t.name for t in tools) == sorted(promised)  # ① names
    for tool in tools:
        want, schema = promised[tool.name], tool.input_schema
        text = tool.description
        assert sorted(schema["properties"]) == sorted(want["args"]), tool.name
        assert sorted(schema.get("required", [])) == sorted(want["required"])
        assert tool.annotations.read_only_hint is want["read_only"]  # ②
        for word in want["words"]:  # ③ what the model must keep reading
            assert word in text, f"{tool.name} lost {word!r}"
# endregion


# region: snapshot
def scrub(result) -> dict:
    data = result.model_dump(mode="json", by_alias=True, exclude_none=True)
    data.pop("_meta", None)  # ① the server's name stamp (chapter 2)
    return data


@pytest.mark.anyio
async def test_snapshot(client):
    got = {name: scrub(await client.call_tool("get_stock", {"sku": sku}))
           for name, sku in [("get_stock", "LAV-HID"), ("unknown_sku", "NOPE")]}
    asked = await client.session.call_tool(  # ② round 1 of place_order
        "place_order", {**ORDER, "order_key": "SN-1"}, allow_input_required=True)
    got["place_order"] = scrub(asked)["inputRequests"]  # not the sealed state
    saved = HERE / "snapshots" / "ch12.json"
    if os.environ.get("SNAPSHOT_UPDATE") == "1":  # ③ only on purpose
        saved.write_text(json.dumps(got, indent=2, sort_keys=True) + "\n")
    assert got == json.loads(saved.read_text())
# endregion


# region: host-offline
@pytest.mark.anyio
async def test_host_asks_before_a_write(shop_db, monkeypatch):
    model = FakeModel([{"tool_calls": [{"id": "c1", "name": "reserve_item",
                                        "arguments": ORDER}]},
                       {"text": "Nothing was reserved."}])  # ① the script
    monkeypatch.setattr("host.loop.complete",
                        lambda msgs, tools, **_: model.complete(msgs, tools))
    toolbox = AskFirst(lambda question: "n", allow={"get_stock"})  # ② says no
    async with Client(shop.build()) as client:
        await toolbox.add("shop", client, prefix=False)
        done = await run_loop([{"role": "user", "content": "Hold one lavender."}],
                              toolbox, feature="test")
        stock = await client.call_tool("get_stock", {"sku": "LAV-HID"})
    sent = model.calls[1]["messages"][-1]["content"]  # ③ what the model read
    assert sent == "The person said no; the tool did not run."
    assert done["answer"] == "Nothing was reserved."
    assert stock.structured_content["units"]["Millbeck"] == 2  # ④ unchanged
# endregion
# solutions/ch12_ex1.txt changes a description and runs this file (exercise 1);
# solutions/ch12_ex2.py tests the decline branch with the client fixture (exercise 2).
