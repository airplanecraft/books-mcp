"""Chapter 9 offline: the HTTP app in process (no port) and its Origin check.
Book: Chapter 9, section 9.5
Run: python -m pytest -q tests/test_ch09.py
"""
from starlette.testclient import TestClient

from brackenfold import server as shop, store
from solutions import ch09_ex2

HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
           "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/list"}
LIST = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {"_meta": {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}}}


def post(host: str, origin: str, security=None) -> int:  # one tools/list from a page at origin
    app = shop.build().streamable_http_app(host=host, transport_security=security)  # as run()
    with TestClient(app, base_url="http://127.0.0.1:8765") as client:
        return client.post("/mcp", json=LIST, headers={**HEADERS, "Origin": origin}).status_code


def test_origin_check_only_for_loopback(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    assert post("127.0.0.1", "http://localhost:3000") == 200
    assert post("127.0.0.1", "http://evil.example") == 403
    assert post("0.0.0.0", "http://evil.example") == 200  # no check when bound to all
    assert post("127.0.0.1", "http://shop.example", ch09_ex2.SECURITY) == 200  # exercise 2
    assert post("127.0.0.1", "http://evil.example", ch09_ex2.SECURITY) == 403

# solutions/ch09_ex2.py is checked above. solutions/ch09_ex1.txt (one row for ch09/probe.sh) and
# solutions/ch09_ex3.py need a running server on port 8765, so the offline tests do not run them.
