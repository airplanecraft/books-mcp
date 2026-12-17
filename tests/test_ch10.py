"""Chapter 10 offline: the protected server in process, with tokens signed by the demo issuer's key.
Book: Chapter 10, section 10.4
Run: python -m pytest -q tests/test_ch10.py
"""
import time
from types import SimpleNamespace

import jwt
from starlette.middleware import Middleware
from starlette.testclient import TestClient

from authserver import config
from brackenfold import auth, store
from ch10 import wrong_mount
from solutions import ch10_ex2  # solutions/ch10_ex2.py, checked below

STOCK = {"sku": "ROS-OFF", "store": "Harlow Road", "units": 24}
ORDER = {"sku": "LAV-HID", "store": "Millbeck", "quantity": 1, "customer": "alice", "order_key": "T-1"}
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {"elicitation": {"form": {}}}}


def token(who: str, scope: str, aud: str = auth.URL) -> str:  # what the issuer's /token signs
    claims = {"iss": config.ISSUER, "sub": who, "aud": aud, "client_id": "brackenfold-host",
              "scope": scope, "exp": int(time.time()) + 60}
    return jwt.encode(claims, config.KEY, algorithm="RS256", headers={"kid": "demo-1"})


def calls(app, *requests) -> list[tuple[int, str]]:  # (token, tool, arguments) -> status, challenge
    sent = {"Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/call"}
    with TestClient(app, base_url="http://127.0.0.1:8765") as client:
        got = [client.post("/mcp", headers=sent | {"Mcp-Name": name, "Authorization": f"Bearer {t}"}, json={"jsonrpc": "2.0",
               "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args, "_meta": META}})
               for t, name, args in requests]
    return [(r.status_code, r.headers.get("www-authenticate", "")) for r in got]


def test_protected_server(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    monkeypatch.setattr(jwt.PyJWKClient, "get_signing_key_from_jwt",  # the issuer's key, no HTTP
                        lambda self, _: SimpleNamespace(key=config.KEY.public_key()))
    alice, sam = token("alice", "catalog:read orders:write"), token("sam", "catalog:read stock:write")
    got = calls(auth.protected_app(), ("x", "get_stock", {"sku": "ROS-OFF"}),
                (token("alice", "catalog:read", "http://127.0.0.1:8766/mcp"), "get_stock", {"sku": "ROS-OFF"}),
                (alice, "update_stock", STOCK), (sam, "update_stock", STOCK), (sam, "place_order", ORDER))
    assert [s for s, _ in got] == [401, 401, 403, 200, 403] and 'scope="stock:write"' in got[2][1]
    assert "scope=" not in got[0][1]  # the SDK's 401 names no scope
    assert calls(wrong_mount.wrong_app(), (alice, "update_stock", STOCK))[0][0] == 200  # the pitfall
    app = auth.protected_app()
    app.user_middleware[-1] = Middleware(ch10_ex2.Hierarchy, metadata=auth.METADATA)
    assert calls(app, (sam, "place_order", ORDER))[0][0] == 200  # exercise 2: input_required
# solutions/ch10_ex1.txt and solutions/ch10_ex3.txt are cases for ch10/probe.sh: they need both servers running.
