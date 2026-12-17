# Chapter 9: Over the network: Streamable HTTP

Run this chapter as the book shows it: `git checkout ch09` (the repository at the end of chapter 9).
Only `sh ch09/probe.sh ask` calls the model (3 calls); `OFFLINE=1` replays them. Every other case calls no model. You need `curl`.

| File | Listing | What it does | Run |
|---|---|---|---|
| `brackenfold/http.py` | 9.1, 9.5 | The shop's server over Streamable HTTP on 127.0.0.1:8765; one sealing key for every copy from `BRACKENFOLD_STATE_SECRET` | `uv run python -m brackenfold.http` |
| `ch09/ask.py` | 9.2 | Chapter 6's host and model, connected by URL | `sh ch09/probe.sh ask` |
| `ch09/probe.sh` | 9.3, 9.4 | curl against its own servers, one case per run: `ok`, `ask`, `errors`, `stream`, `cancel`, `state`, `older`, `listen`; prints the servers' logs at the end | `sh ch09/probe.sh errors` |
| `host/servers.py` | (not printed) | `stdio()` now passes a URL to the SDK's `Client` as it is | `sh ch09/probe.sh ask` |
| `brackenfold/server.py` | (not printed) | `build()` takes the sealing policy from `brackenfold/http.py` | `uv run python -m brackenfold.http` |
| `tests/test_ch09.py` | (not printed) | Builds the HTTP app in process, without a port: the Origin check on 127.0.0.1, none on 0.0.0.0, exercise 2 | `uv run pytest -q tests/test_ch09.py` |

Settings used in this chapter: `BRACKENFOLD_PORT` (default 8765), `BRACKENFOLD_STATE_SECRET` (at least 32 bytes; the same value for every copy of the server).

Key output (recorded): `both-2099       HTTP/1.1 400 Bad Request {"jsonrpc":"2.0","id":1,"error":{"code":-32022,"message":"Unsupported protocol version","data":{"supported":["2026-07-28"],"requested":"2099-01-01"}}}`

Exercises: `solutions/ch09_ex1.txt` (one row for `ch09/probe.sh`), `solutions/ch09_ex2.py` (checked by `uv run pytest -q tests/test_ch09.py`), `solutions/ch09_ex3.py` (start `uv run python -m brackenfold.http` first).
