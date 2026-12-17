# Chapter 3: Looking inside: the Inspector and a client of your own

Run this chapter as the book shows it: `git checkout ch03` (the repository at the end of chapter 3).
Nothing here calls a model: no key is needed, and every run is real. `inspect.sh`, `inspector_eras.sh` and `web.sh` need Node for the Inspector (Node 22 from 22.23.4, Node 24 from 24.22.1, or 26.12.1 and later); the Python files and `wrong_folder.sh` do not.

| File | Listing | What it does | Run |
|---|---|---|---|
| `ch03/inspect.sh` | (command in section 3.2) | Lists the tools of the chapter 2 server with the Inspector's command-line client | `sh ch03/inspect.sh` |
| `ch03/client.py` | 3.1 | Our own client: starts the chapter 2 server, lists its tools, calls `search_plants` | `uv run python -m ch03.client` |
| `ch03/tap.py` | 3.2 | Sits on the pipes between a client and a stdio server and logs every line to `.state/wire.log` | used by the two files below |
| `ch03/two_eras.py` | 3.3 | Connects our client twice through the tap, with `mode="auto"` and `mode="legacy"` | `uv run python -m ch03.two_eras` |
| `ch03/inspector_eras.sh` | (command in section 3.5) | The Inspector in its default era and with `--protocol-era modern`, through the tap | `sh ch03/inspector_eras.sh` |
| `ch03/wrong_folder.sh` | (section 3.7) | Runs the client of Listing 3.1 from another folder, where the server cannot start | `sh ch03/wrong_folder.sh` |
| `ch03/web.sh` | (section 3.6) | Starts the Web Inspector for ten seconds without a browser and prints its banner, token hidden | `sh ch03/web.sh` |

Key output (recorded): `mode=legacy: protocol version 2025-11-25`

Exercises: `solutions/ch03_ex1.py`, `solutions/ch03_ex2.sh` (needs Node), `solutions/ch03_ex3.py`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch03.py`.
