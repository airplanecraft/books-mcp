# Chapter 8: State without sessions

Run this chapter as the book shows it: `git checkout ch08` (the repository at the end of chapter 8).
Only `ch08/carry.py` calls the model; `OFFLINE=1` replays its recordings. `ch08/session.py` calls no model.

| File | Listing | What it does | Run |
|---|---|---|---|
| `brackenfold/baskets.py` | 8.1, 8.2, 8.3, 8.4 | `add_to_basket` and `view_basket`: a random basket handle, a lifetime, an error that says how to recover | `uv run python -m ch08.session basket` |
| `ch08/session.py` | 8.5, 8.9 | Drives the shop's server over stdio: `basket`, `expired`, `progress`, `notoken`, `cancel`, `close`; `--wire`, `--server` | `uv run python -m ch08.session cancel --wire` |
| `ch08/carry.py` | 8.6 | Does the model send back the handle it was given? `ch08/baskets.yaml`, three runs per message | `uv run python -m ch08.carry` |
| `brackenfold/store.py` | 8.7 | The lifespan: one database connection for the server's whole life | `uv run python -m ch08.session basket` |
| `brackenfold/exports.py` | 8.8 | `export_orders`: one second per order, progress after each, a log line when cancelled | `uv run python -m ch08.session progress --wire` |
| `ch08/baskets.yaml` | (data) | Three messages and the rule, written before the runs | `uv run python -m ch08.carry` |
| `brackenfold/server.py` | (not printed) | The assembly now passes the lifespan and registers the three new tools; `BRACKENFOLD_LOG_LEVEL` sets the log level | `uv run python -m brackenfold.server` |

Settings used in this chapter: `BRACKENFOLD_BASKET_TTL` (seconds a basket lives after its last change, default 24 hours), `BRACKENFOLD_HANDLE_SEED` (predictable handles, for the book's recordings only), `BRACKENFOLD_LOG_LEVEL` (for example `DEBUG`).

Key output (recorded): `>>> {"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":2,"reason":"caller cancelled"}}`

Exercises: `solutions/ch08_ex1.py`, `solutions/ch08_ex2.py`, `solutions/ch08_ex3.yaml`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch08.py`.
