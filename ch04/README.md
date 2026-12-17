# Chapter 4: Tools a model can use well

Run this chapter as the book shows it: `git checkout ch04` (the repository at the end of chapter 4).
Later chapters add tools to the same server, so the tool list on the latest commit is longer than the one recorded here.
Only `compare_descriptions.py` calls the model; `OFFLINE=1` replays its 160 recorded calls. The shop's data is fictional; `uv run python -m brackenfold.seed --seed 7` rebuilds it.

| File | Listing | What it does | Run |
|---|---|---|---|
| `brackenfold/store.py` | 4.1 | Opens `.state/store.db` for one tool call, building it on first use | used by the tools |
| `brackenfold/tools.py` | 4.2, 4.5, 4.6, 4.12 | `search_plants`, `get_stock`, their result shapes and `register()` | used by `brackenfold/server.py` |
| `brackenfold/descriptions.yaml` | 4.3 | What the model reads about each tool (version 2) | read by `brackenfold/server.py` |
| `ch04/descriptions_v1.yaml` | 4.4 | Short descriptions, alike (version 1) | `--descriptions ch04/descriptions_v1.yaml` |
| `ch04/value_error.py` | 4.7 | A naive server: a bare `dict` and a `ValueError` | `uv run python -m ch04.value_error` |
| `ch04/try_tools.py` | 4.8 | Calls `get_stock` on both servers and prints the two kinds of result; with `--list`, what `tools/list` says about output schemas and annotations | `uv run python -m ch04.try_tools`; `uv run python -m ch04.try_tools --list` |
| `ch04/two_errors.py` | 4.9, 4.10 | Bad `tools/call` requests by hand: a protocol error and tool execution errors | `uv run python -m ch04.two_errors` |
| `brackenfold/reservations.py` | 4.11, 4.13 | `reserve_item`, `get_order` and `register()` | used by `brackenfold/server.py` |
| `ch04/compare_descriptions.py` | 4.14, 4.15, 4.16, 4.17 | 16 tasks from `ch04/tasks.yaml`, 5 runs each, for both versions | `OFFLINE=1 uv run python -m ch04.compare_descriptions` |
| `brackenfold/server.py`, `brackenfold/seed.py` | (not printed) | Assemble the server; build the database | `uv run python -m brackenfold.server` |

Key output (recorded): `right runs: v1 40/80, v2 42/80`

Exercises: `solutions/ch04_ex1.py` (calls the model; offline it replays), `solutions/ch04_ex2.py`, `solutions/ch04_ex3.py`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch04.py`.
