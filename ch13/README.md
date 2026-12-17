# Chapter 13: Evals: does the model use your server well?

Run this chapter as the book shows it: `git checkout ch13` (the repository at the end of chapter 13).
The runs call the model: put your DeepSeek key in `.env`, or add `OFFLINE=1` to replay the book's recorded calls. `python -m evals.report` reads the recorded results in `evals/results/` and calls no model. Section 13.5 needs `git` (it makes a worktree of tag `ch07` in `.state/ref-ch07`).

| File | Listing | What it does | Run |
|---|---|---|---|
| `evals/cases.yaml` | 13.1 | The eval set: forty cases, the rule that judges a run, the system message | (data) |
| `evals/run.py` | 13.2, 13.3, 13.9 | Runs every case five times through our host, each run from a fresh shop and fresh servers; `--ref ch07` runs the server of that tag | `uv run python -m evals.run --trial` |
| `evals/thresholds.yaml` | 13.4 | The pass lines, written before the first run, and the rule for the trial run | (data) |
| `evals/score.py` | 13.5, 13.6, 13.7 | Right tools, then right arguments, for one run and for one case | `uv run python -m evals.report` |
| `evals/report.py` | 13.8, 13.10, 13.11 | The report: the table, the pass lines, the comparison with tag `ch07`, the comparison with Tarrowby connected, the cost | `uv run python -m evals.report` |
| `evals/results/*.jsonl` | (not printed) | One JSON line per recorded run: `trial`, `ch07`, `head`, `head+tarrowby` | (data) |
| `tests/test_ch13.py` | (not printed) | The scoring rule on hand-made calls; one run with the stand-in model | `uv run pytest -q tests/test_ch13.py` |

The main batch, as recorded (three groups, one per command):

```text
uv run python -m evals.run --ref ch07 --old    # 30 old cases, server of tag ch07
uv run python -m evals.run                     # 40 cases, nine tools
uv run python -m evals.run --tarrowby          # 40 cases, eleven tools
uv run python -m evals.report
```

Key output (recorded): `more tools, 9 -> 11: head 0.960, +tarrowby 0.895, drop +0.065 <= 0.05 FAIL`

Exercises: compare the five ambiguous cases in `solutions/ch13_ex1.yaml` with the main case file. Rescore the saved runs with `uv run python -m evals.report --thresholds solutions/ch13_ex2.yaml`. Use `solutions/ch13_ex3.yaml` to check the routes and expected arguments in your courier cases. All three exercises work offline.
