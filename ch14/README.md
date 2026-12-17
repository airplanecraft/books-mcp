# Shipping the fictional shop

At tag `ch14`, run `uv build --wheel` and `uv run python -m ch14.inspect_wheel`. Inspect the built archive before installing it. A fresh installation needs access to its pinned dependencies or a local cache.

| File | Listing | Check |
|---|---|---|
| `pyproject.toml` | 14.1 | Maps the executable to `brackenfold.launch:main`. |
| `ch14/inspect_wheel.py` | 14.2 | Prints the entry point, two data checks and the private-file count. |
| `ch14/connect.py` | 14.3 | Run with the absolute path to the installed command. The client lists tools and reads stock in a fresh temporary directory. |
| `ch14/hosts/` | Companion files | Use the example for your host and replace the absolute wheel path. |
| `server.json` | Companion file | Example catalogue entry for a local wheel. The namespace is a placeholder. |

Key output: `installed shop tools: 9`. The chapter ships no external service or registry entry. For the exercises see `solutions/ch14_ex1.txt` and `solutions/ch14_ex2.json`.
