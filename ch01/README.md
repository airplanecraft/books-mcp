# Chapter 1: What MCP is, and a first tool call

Run this chapter as the book shows it: `git checkout ch01` (the repository at the end of chapter 1).
Needs a DeepSeek key in `.env` only to run the calls for real; `OFFLINE=1` replays the recorded ones from `replay/`.

| File | Listing | What it does | Run |
|---|---|---|---|
| `common.py` | 1.1 | Reads one value from the environment or `.env`; the `OFFLINE` switch | used by the gateway |
| `host/gateway.py` | 1.2 | The model gateway: `complete()`, the one function every model call goes through | `uv run python -m ch01.hello` |
| `ch01/hello.py` | 1.3 | One plain question; prints the answer, the tokens and the cost | `uv run python -m ch01.hello` |
| `ch01/first_tool.py` | 1.4, 1.5, 1.6, 1.7 | `count_stock`, its JSON Schema, the tool round trip, two questions | `uv run python -m ch01.first_tool` |
| `host/stand_in.py` | 1.8 | The stand-in model `FakeModel(script)` | `uv run python -m ch01.stand_in` |
| `ch01/stand_in.py` | 1.9 | The round trip of Listing 1.6 against a stand-in model | `uv run python -m ch01.stand_in` |
| `host/ledger.py` | — | The price table, one ledger line per call, the stop line `MCP_STOP_USD` | used by the gateway |
| `host/replay.py` | — | Offline replay: the key of a request, and `ReplayMissing` | `OFFLINE=1 uv run python -m ch01.first_tool` |

Key output (recorded): `tool call: count_stock {"plant": "lavender"}`

Exercises: `solutions/ch01_ex1.py`, `solutions/ch01_ex2.py`, `solutions/ch01_ex3.py`; checked by `uv run pytest -q tests/test_solutions.py`.
