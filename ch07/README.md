# Chapter 7: Asking the human

Run this chapter as the book shows it: `git checkout ch07` (the repository at the end of chapter 7).
Only `ch07/ask.py` calls the model; `OFFLINE=1` replays its recordings. `ch07/rounds.py` calls no model.
Answers to the host's questions and the server's form are fed from a file (`ch07/answers.txt`) in the book's runs; without `--answers` you type them.

| File | Listing | What it does | Run |
|---|---|---|---|
| `host/confirm.py` | 7.1, 7.2 | `AskFirst`: asks a person before any tool not on the allow list; starts servers with a form callback | used by `ch07/ask.py` |
| `ch07/ask.py` | 7.3 | One question through the asking host; `--count` runs `ch07/orders.yaml` three times per message | `uv run python -m ch07.ask --answers ch07/answers.txt` |
| `host/elicit_ui.py` | 7.4 | The server's form in the terminal; `from_file()` feeds answers from a file | used by `host/confirm.py` |
| `brackenfold/orders.py` | 7.5, 7.6, 7.7, 7.8 | `place_order` with elicitation, an order key and its description; the state's time window | `uv run python -m ch07.rounds accept` |
| `ch07/rounds.py` | 7.9 | Drives `place_order` round by round: accept, decline, cancel, tamper, swap, ttl, restart, replay; `--wire`, `--server` | `uv run python -m ch07.rounds tamper` |
| `ch07/orders.yaml` | (data) | Ten messages and the rule, written before the runs | `uv run python -m ch07.ask --count ch07/orders.yaml` |
| `brackenfold/server.py` | (not printed) | The assembly now registers `place_order` | `uv run python -m brackenfold.server` |

Key output (recorded): `round 2 again: Already placed: order key AF-1 is order O-1009.`

Exercises: `solutions/ch07_ex1.py`, `solutions/ch07_ex2.py`, `solutions/ch07_ex3.txt`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch07.py`.

For the revised examples in the English edition, select `mcp-en-20261217-r1` and run `uv run pytest -q tests/test_ch07.py`. The original chapter tag reproduces the recorded runs.
