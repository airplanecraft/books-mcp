# Chapter 6: Your own host: DeepSeek meets MCP

Run this chapter as the book shows it: `git checkout ch06` (the repository at the end of chapter 6).
The model calls need a DeepSeek key in `.env`; `OFFLINE=1` in front of a command replays the book's recordings instead.
Tarrowby Couriers is fictional, and so are its zones `BK1` to `BK9` and its consignments.

| File | Listing | What it does | Run |
|---|---|---|---|
| `host/servers.py` | 6.1, 6.2, 6.10 | Lists every tool page by page; starts the servers; the tool box with prefixes | used by `ch06/ask.py` |
| `host/adapter.py` | 6.3, 6.4, 6.17 | MCP tool to model tool, tool result to text, strict mode | used by `host/servers.py` |
| `host/loop.py` | 6.5, 6.6 | The agent loop with its step limit | used by `ch06/ask.py` |
| `ch06/ask.py` | 6.7 | One question through the host; `--two`, `--limit`, `--separator`, `--prompt`, `--attach`, `--strict` | `uv run python -m ch06.ask` |
| `tarrowby/tools.py` | 6.8, 6.9 | Tarrowby's `quote_delivery` and `get_order` | used by `tarrowby/server.py` |
| `host/context.py` | 6.11, 6.12, 6.13 | A prompt or an attached resource as messages for the model | `uv run python -m ch06.ask --prompt` |
| `ch06/count.py` | 6.14, 6.15, 6.16 | Runs a question file three times per question and counts | `uv run python -m ch06.count` |
| `ch06/questions.yaml`, `ch06/two_servers.yaml` | (data) | The questions and their rule, written before the runs | `uv run python -m ch06.count ch06/two_servers.yaml` |
| `tarrowby/server.py`, `tarrowby/data.yaml` | (not printed) | The assembly of Tarrowby's server, and its made-up data | `uv run python -m tarrowby.server` |

Key output (recorded): `answer: Both are in stock at Millbeck: Rosemary (20) and Catmint (12).`

Exercises: `solutions/ch06_ex1.yaml`, `solutions/ch06_ex2.yaml`, `solutions/ch06_ex3.py`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch06.py`.

For the revised examples in the English edition, select `mcp-en-20261217-r2` and run `uv run pytest -q tests/test_ch06.py`. The original chapter tag reproduces the recorded runs.
