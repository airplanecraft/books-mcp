# Chapter 5: Resources and prompts

Run this chapter as the book shows it: `git checkout ch05` (the repository at the end of chapter 5).
Nothing in this chapter calls a model. The care notes in `brackenfold/data/care/` are fictional care notes, not horticultural advice.

| File | Listing | What it does | Run |
|---|---|---|---|
| `brackenfold/resources.py` | 5.1, 5.3, 5.4 | The 30 written care notes as resources, and the template `brackenfold://plants/{sku}/care` | used by `brackenfold/server.py` |
| `ch05/read_care.py` | 5.2 | Lists resources and templates, reads two notes | `uv run python -m ch05.read_care` |
| `brackenfold/links.py` | 5.5, 5.6 | `search_plants` with a resource link per plant | used by `brackenfold/server.py` |
| `ch05/links.py` | 5.7 | Calls `search_plants` and follows its links | `uv run python -m ch05.links` |
| `brackenfold/prompts.py` | 5.8, 5.10, 5.11 | The `seasonal_plan` prompt and the completion handler | used by `brackenfold/server.py` |
| `ch05/prompt_menu.py` | 5.9 | Shows prompts as a menu and gets the plan | `uv run python -m ch05.prompt_menu` |
| `ch05/complete.py` | 5.12 | Six completion requests | `uv run python -m ch05.complete` |
| `ch05/missing.py` | 5.13 | Three URIs the shop cannot serve | `uv run python -m ch05.missing` |
| `ch05/pages.py` | 5.14 | Paged lists, checked by running | `uv run python -m ch05.pages` |
| `ch05/paged_server.py`, `brackenfold/server.py` | (not printed) | A tiny server that lists two resources per page; the assembly of the shop's server | started by `ch05/pages.py`; `uv run python -m brackenfold.server` |

Key output (recorded): `DRY-FIL care: listed False; - No written care note yet; ask in store.`

Exercises: `solutions/ch05_ex1.py`, `solutions/ch05_ex2.py`, `solutions/ch05_ex3.py`; checked by `uv run pytest -q tests/test_solutions.py tests/test_ch05.py`.
