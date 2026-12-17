"""Judges eval runs by the rule in evals/cases.yaml: the right tools, then the right arguments.
Book: Chapter 13, section 13.4
Run: python -m evals.report
"""
import json
from pathlib import Path

import yaml

SHOP = "brackenfold__"  # the prefix our host adds when two servers are connected


def load(path: str | Path) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def results(path: str | Path) -> dict[str, list[dict]]:
    """One JSON line per run -> case id -> its runs."""
    runs: dict[str, list[dict]] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        run = json.loads(line)
        runs.setdefault(run["case"], []).append(run)
    return runs


# region: tools-right
def tools_right(case: dict, calls: list[dict]) -> bool:
    """Every expected group got a call, and no tool off the list was called."""
    names = {call["name"].removeprefix(SHOP) for call in calls}  # ①
    listed = {name for group in case["tools"] for name in group}
    listed |= set(case.get("allow", []))
    return (all(names & set(group) for group in case["tools"])
            and names <= listed)
# endregion


# region: args-right
def matches(want: object, got: object) -> bool:
    if isinstance(want, str):  # ② text: contained, ignoring case
        return want.lower() in str(got).lower()
    return want == got


def args_right(case: dict, calls: list[dict]) -> bool:
    """Right tools, and each tool under args got one call with those values."""
    if not tools_right(case, calls):
        return False
    for tool, wanted in case.get("args", {}).items():
        made = [c["arguments"] for c in calls
                if c["name"].removeprefix(SHOP) == tool]
        if not any(all(matches(value, args.get(key))
                       for key, value in wanted.items()) for args in made):
            return False
    return True
# endregion


# region: case-score
def case_score(case: dict, runs: list[dict]) -> tuple[int, int]:
    """How many runs of one case had the right tools; how many also the arguments."""
    return (sum(tools_right(case, run["calls"]) for run in runs),
            sum(args_right(case, run["calls"]) for run in runs))
# endregion
