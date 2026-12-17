# Chapter 2: A server in twenty lines

Run this chapter as the book shows it: `git checkout ch02` (the repository at the end of chapter 2).
Nothing here calls a model: no key is needed, and every run is real.

| File | Listing | What it does | Run |
|---|---|---|---|
| `ch02/server.py` | 2.1 | The first MCP server: one tool, `search_plants`, over standard input and output | `uv run python -m ch02.server` (waits for input; Ctrl+D stops it) |
| `ch02/talk_raw.py` | 2.2, 2.3, 2.4 | Talks to a server by hand: one JSON-RPC line out, one line back; three orders of messages | `uv run python -m ch02.talk_raw first-try` (or `envelope`, `too-late`) |
| `ch02/broken_print.py` | 2.5 | The same server with a `print()` in the tool | `uv run python -m ch02.talk_raw envelope --server ch02.broken_print` |

Key output (recorded): `<<< {"jsonrpc":"2.0","id":2,"error":{"code":-32600,"message":"this connection serves the handshake protocol era; requests carrying the 2026-07-28 envelope are not accepted on it"}}`

Exercises: `solutions/ch02_ex1.py`, `solutions/ch02_ex2.py`, `solutions/ch02_ex3.py`, `solutions/ch02_ex4.py`; checked by `uv run pytest -q tests/test_solutions.py`.
