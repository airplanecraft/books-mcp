# MCP, Step by Step

The code of the book *MCP, Step by Step: Build, secure, test, and ship a Model Context Protocol server, and the client that calls it, in Python*, edition 2026-12: **Brackenfold Garden Supply** (a fictional garden shop) and its MCP server, a second fictional server for **Tarrowby Couriers**, and a small host of our own that lets DeepSeek call both. Every listing in the book is a named region of a file in this repository.

Clone the companion repository:

```sh
git clone https://github.com/airplanecraft/books-mcp.git
cd books-mcp
```

License: MIT.

The fifteen chapters follow the shop from a stock lookup to an order shared with a courier. Each `chNN/README.md` identifies the files and commands for that chapter.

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
| `tarrowby/` | The courier MCP server | 6 |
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

For the revised English listings and offline regression cases, select `mcp-en-20261217-r2`. Run `uv run pytest -q tests/test_ch06.py tests/test_ch07.py` there. The original chapter tags reproduce their recorded model requests.

## Replaying the first example

Run the commands from the companion root. The chapter tag fixes the tool definitions and the request used for replay.

```sh
git checkout ch01
uv sync --frozen
OFFLINE=1 uv run python -m ch01.first_tool
```

This example reads a saved tool request, looks up the plant on the fictional shelf and replays the final reply. A missing recording identifies a mismatch with the saved request. The first installation may need network access to fetch Python packages. Replaying the completed lookup uses no provider key.
