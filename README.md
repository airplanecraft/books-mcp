# MCP, Step by Step

The code of the book *MCP, Step by Step: Build, secure, test, and ship a Model Context Protocol server, and the client that calls it, in Python*, edition 2026-12: **Brackenfold Garden Supply** (a fictional garden shop) and its MCP server, a second fictional server for **Tarrowby Couriers**, and a small host of our own that lets DeepSeek call both. Every listing in the book is a named region of a file in this repository.

Repository: https://github.com/airplanecraft/books-mcp.git

License: MIT.

> **Status: work in progress.** The chapters are being written in order; this file grows with them. So far the repository has the model gateway of chapter 1 (`common.py`, `host/`) and its offline tests.

## What you need

- Python 3.12 and `uv`. The book was verified with Python 3.12.12, `mcp` 2.3.0 and the packages pinned in `uv.lock`, in protocol version 2026-07-28.
- Node 22.23.4+, 24.22.1+ or 26.12.1+ for the Inspector (chapter 3, section 12.7). Without it, read the recordings.
- A DeepSeek key for the steps that call the model. `OFFLINE=1` replays the recorded calls instead, and every test runs offline.
- Recorded on macOS (Apple silicon); we did not try Linux or Windows.

## Layout

| Folder | What is in it | First chapter |
|---|---|---|
| `common.py` | Reads one value from the environment or `.env`; the `OFFLINE` switch | 1 |
| `host/` | Our own host: `gateway.py` (every model call), `ledger.py` (cost and the stop line), `stand_in.py` (the stand-in model), `replay.py` (offline replay); later the loop, the tool adapter and the confirmations | 1 |
| `brackenfold/` | The shop's MCP server, growing chapter by chapter | 4 |
| `tarrowby/` | The second MCP server | 6 |
| `authserver/` | A demo issuer for chapter 10; do not deploy it | 10 |
| `chNN/` | The demo scripts of chapter NN and its `README.md` | 1 |
| `tests/` | Offline tests; `solutions.yaml` lists the reference answers that `test_solutions.py` runs | 1 |
| `evals/` | The eval cases, thresholds and scripts | 13 |
| `solutions/` | Reference answers to the exercises | 1 |
| `replay/` | Recorded model replies, read by `OFFLINE=1` | 1 |

## Commands

```text
uv sync                                   # install the pinned packages
uv run pytest -q                          # every test, offline
cp .env.example .env                      # then put your own DeepSeek key in .env
```

## Settings

Environment variables the code reads (put them in front of a command, or in `.env` for the key):

| Variable | What it does | Default |
|---|---|---|
| `DEEPSEEK_API_KEY` | Your DeepSeek key; read from the environment, else from `.env` | none |
| `OFFLINE=1` | Answer every model call from `replay/`, never from the model | off |
| `MCP_MODEL=stand-in` | Answer every model call with the stand-in model | off |
| `MCP_RECORD=1` | Keep each real reply in `replay/` so it can be replayed | off |
| `MCP_USAGE_FILE` | The ledger file | `.state/usage.jsonl` |
| `MCP_STOP_USD` | Refuse new model calls once the whole ledger reaches this many US dollars | `24` |
| `MCP_ENV_FILE` | Where to look for the key when it is not in the environment | `.env` |
| `MCP_REPLAY_DIR` | The folder of recorded replies | `replay` |
| `MCP_CHAPTER` | Written into each ledger line, and the sub-folder of `replay/` | none (`misc`) |

## Tags

`git checkout chNN` gives the repository as it is at the **end** of chapter NN. To run a chapter as the book shows it, check out its tag first: later chapters add tools, so the tool list on the latest commit differs from the one an early chapter recorded.

## Code rules (settled at K1, 2026-12-16)

The repository is one application that grows chapter by chapter: two packages, `brackenfold/` (the shop's server) and `host/` (our own host), a second server `tarrowby/`, and a folder `chNN/` per chapter for its demo scripts. These rules keep the book and the code in step.

1. **A region the book prints never changes.** Once a chapter quotes `# region: name` from a file, that region stays word for word the same in every later commit. Later chapters add new functions, regions or files and hook them up where the server is assembled.
2. **Every recorded run starts from a script in `chNN/`**, and that script does not change after its run is recorded. The assembly files (`brackenfold/server.py`, `tarrowby/server.py`) change from chapter to chapter, so they are never the start of a recording.
3. **The assembly files are plumbing.** Each tool module has plain functions and a `register(mcp)` function; the assembly file calls `register` for the tools a chapter has. The book says in one sentence what an assembly file does and does not print it.
4. **Broken versions live only in demo scripts** (`ch02/server.py`, `ch04/value_error.py`, `ch07/orders_no_idempotency.py`, `ch10/wrong_mount.py`, `ch11/other_basket.py --no-guard`). The packages hold only the good version.
5. **At most three frozen copies** of a changed file, under `chNN/end/`.
6. **No `__init__.py`.** The packages are namespace packages; run modules with `python -m`, for example `uv run python -m brackenfold.server`.
7. **Data is not code.** Descriptions, cases, thresholds, care notes and seed tables are YAML, Markdown or CSV.
8. **Run-time files go to `.state/`**: the database `.state/store.db` (made by `uv run python -m brackenfold.seed --seed 7`), your own `usage.jsonl`, token storage, built wheels. Git ignores it.
9. **Every Python file** starts with a three-line docstring (what it does / `Book: Chapter N, section N.M` / `Run: python …`), has at most 120 lines, and a printed region has at most 40 lines of at most 82 columns.
10. **Keys only in `.env`.** `.env.example` lists the variable names. No key, and no default for one, appears in any file.
11. **Every test runs offline** (stand-in model, replay, in-memory client), on every tag.
12. **Line budget: 5,000 counted lines** (non-blank, non-comment lines of `.py` and `.sh`, tests and solutions included).

## Plan notes (author only; removed at task H0)

- **This folder is its own git repository** (`books/mcp/code/.git`, branch `main`, commits by `Eric W <eric@example.invalid>`, no remote). The main repository ignores the folder (`/.gitignore`: `books/mcp/code/`). Creating a remote or pushing needs the founder's approval. Each chapter ends with the tag `chNN`; task H0 checks every tag.
- **For the author's recordings**: run from `books/mcp/code/` with `MCP_USAGE_FILE=/Users/eric/work/education/books/mcp/lab/usage.jsonl` (one ledger for the whole book), `MCP_ENV_FILE=/Users/eric/work/education/.env`, `MCP_CHAPTER=NN`, and `MCP_RECORD=1` for calls that must replay. The stop line `MCP_STOP_USD=24` is the default. Save the price page first (`docs/plans/book-mcp_author_task.md` section 2.3).
- **Author tools** (in `books/mcp/lab/`, not in this repository, not counted): `count_lines.py` (exit 1 above 5,000), `check_headers.py`, `scan_traces.py`; later `make_trace.py`, `check_outputs.py`, `check_regions.py`.
- The prototype gateway `books/mcp/lab/gateway.py` stays where it is for the spike reports; the book records only through `host/gateway.py`.
