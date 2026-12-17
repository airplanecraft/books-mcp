# Chapter 12: Testing a server

Run this chapter as the book shows it: `git checkout ch12` (the repository at the end of chapter 12).
Nothing in this chapter calls the model. `ch12/check.sh` also needs Node 22.23.4+, 24.22.1+ or 26.12.1+ for the Inspector; without Node it runs the tests and skips that step.

| File | Listing | What it does | Run |
|---|---|---|---|
| `tests/test_ch12.py` | 12.1, 12.3, 12.4, 12.8 | The in-memory client fixture, the contract test, the snapshot test, the host tested offline with the stand-in model | `uv run pytest -v tests/test_ch12.py` |
| `tests/contract.yaml` | 12.2 | What the server promises: tool names, arguments, required arguments, read-only, words in each description | (data) |
| `tests/test_ch12_eras.py` | 12.5, 12.7 | A handshake-era client against the same server; HTTP answers checked in process | `uv run pytest -v tests/test_ch12_eras.py` |
| `tests/http_cases.yaml` | 12.6 | The HTTP requests and the status and error code each must get | (data) |
| `ch12/check.sh` | 12.9 | One command: every test, then the Inspector lists the tools in both eras | `sh ch12/check.sh` |
| `tests/snapshots/ch12.json` | (not printed) | The saved results the snapshot test compares with; `SNAPSHOT_UPDATE=1` writes it again | (data) |
| `tests/conftest.py` | (not printed) | Adds the fixture `shop_db`: a fresh fictional shop for one test | `uv run pytest -q` |
| `tests/test_solutions.py` | (not printed) | A reference answer may now set environment variables (`env:` in `tests/solutions.yaml`) | `uv run pytest -q tests/test_solutions.py` |
| `brackenfold/server.py` | (not printed) | `BRACKENFOLD_DESCRIPTIONS` picks another descriptions file (the red contract run) | `uv run python -m brackenfold.server` |

Settings used in this chapter: `SNAPSHOT_UPDATE=1` (write the snapshot file again), `BRACKENFOLD_DESCRIPTIONS` (a YAML file of tool descriptions; default `brackenfold/descriptions.yaml`), `HTTP_CASES` (a YAML file of HTTP cases; default `tests/http_cases.yaml`).

Key output (recorded): `legacy: 9 tools` and `modern: 9 tools`, then `check: ok`.

Exercises: `solutions/ch12_ex1.txt` (a description changed in a copy), `solutions/ch12_ex2.py` (the decline branch, with the client fixture), `solutions/ch12_ex3.yaml` (two HTTP cases of your own: `HTTP_CASES=solutions/ch12_ex3.yaml uv run pytest -v tests/test_ch12_eras.py -k http`).
