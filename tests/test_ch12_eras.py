"""Chapter 12: compatibility tests: a handshake-era client, and HTTP answers checked in process.
Book: Chapter 12, section 12.5
Run: python -m pytest -v tests/test_ch12_eras.py
"""
import os
from pathlib import Path

import pytest
import yaml
from mcp import Client
from starlette.testclient import TestClient

from brackenfold import server as shop

HERE = Path(__file__).resolve().parent
NS = "io.modelcontextprotocol"


# region: legacy
async def era(mode: str) -> tuple:
    async with Client(shop.build(), mode=mode) as client:  # ① no raise_exceptions
        names = [t.name for t in (await client.list_tools()).tools]
        found = await client.call_tool("search_plants", {"query": "lav"})
        return client.protocol_version, names, found


@pytest.mark.anyio
async def test_legacy_client(shop_db):
    new_version, new_names, new_found = await era("auto")
    old_version, old_names, old_found = await era("legacy")
    assert (new_version, old_version) == ("2026-07-28", "2025-11-25")
    assert new_names == old_names  # ② the same nine tools
    assert new_found.structured_content == old_found.structured_content
    assert new_found.meta and not old_found.meta  # ③ only in 2026-07-28
# endregion


# region: http-status
CASES_FILE = Path(os.environ.get("HTTP_CASES", HERE / "http_cases.yaml"))  # ①
CASES = yaml.safe_load(CASES_FILE.read_text())["cases"]


@pytest.mark.parametrize("case", CASES, ids=[c["name"] for c in CASES])
def test_http_status(case, shop_db):
    version = case.get("version", "2026-07-28")
    method = case.get("method", "tools/list")
    meta = {f"{NS}/protocolVersion": version, f"{NS}/clientCapabilities": {}}
    body = {"jsonrpc": "2.0", "id": 1, "method": method,
            "params": case.get("params", {"_meta": meta})}
    sent = {"Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": version, "Mcp-Method": method,
            **case.get("headers", {})}
    app = shop.build().streamable_http_app(host="127.0.0.1")  # ② no port
    with TestClient(app, base_url="http://127.0.0.1:8765") as http:
        got = http.request(case.get("verb", "POST"), "/mcp", json=body,
                           headers={k: v for k, v in sent.items() if v})
    assert got.status_code == case["status"]
    if "code" in case:  # ③ the JSON-RPC error code in the body
        assert got.json()["error"]["code"] == case["code"]
    assert ("mcp-session-id" in got.headers) is case.get("session", False)
# endregion
