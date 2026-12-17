"""Measures two versions of the tool descriptions: 16 tasks, 5 runs each, one model call per run.
Book: Chapter 4, section 4.7
Run: python -m ch04.compare_descriptions
"""
import asyncio
import hashlib
import json
import sys
from pathlib import Path

import yaml
from mcp import Client, StdioServerParameters

from common import REPO
from host.gateway import complete
from host.replay import ReplayMissing

HERE = Path(__file__).resolve().parent
VERSIONS = {"v1": HERE / "descriptions_v1.yaml",
            "v2": REPO / "brackenfold" / "descriptions.yaml"}
PLAN = yaml.safe_load((HERE / "tasks.yaml").read_text(encoding="utf-8"))
SHORT = {"search_plants": "S", "get_stock": "G", "reserve_item": "R",
         "get_order": "O"}


# region: model-tools
async def model_tools(descriptions: Path) -> list[dict]:
    """The server's tools, in the shape the model API takes."""
    params = StdioServerParameters(command=sys.executable, cwd=REPO, args=[
        "-m", "brackenfold.server", "--descriptions", str(descriptions)])
    async with Client(params) as client:
        listed = await client.list_tools()
    return [{"type": "function", "function": {  # ① name, description, schema
        "name": tool.name, "description": tool.description,
        "parameters": tool.input_schema}} for tool in listed.tools]
# endregion


# region: one-run
def tools_asked(ask: str, tools: list[dict], note: str) -> tuple[list, float]:
    """One model call: the tools it asked for, in order, and the cost."""
    messages = [{"role": "system", "content": PLAN["system"]},
                {"role": "user", "content": ask}]
    reply = complete(messages, tools=tools, feature="ch04-compare", note=note)
    return [call["name"] for call in reply["tool_calls"]], reply["usd"]  # ②
# endregion


# region: score
def right(expected: str, names: list[str]) -> bool:
    """The rule in tasks.yaml, written before the first run."""
    if expected == "none":
        return not names  # ③ no tool call at all
    return bool(names) and names[0] == expected  # ④ the first call counts
# endregion


# region: compare
def compare(versions: dict, score=right, runs: int = 5) -> None:
    seen, cost = {}, 0.0
    for version, path in versions.items():
        tools = asyncio.run(model_tools(path))
        digest = hashlib.sha256(json.dumps(tools).encode()).hexdigest()[:12]
        print(f"{version}: {len(tools)} tools, tool list sha256 {digest}")
        for task in PLAN["tasks"]:
            for run in range(1, runs + 1):  # ⑤ the same request, five times
                note = f"{version} {task['id']} run {run}"
                names, usd = tools_asked(task["ask"], tools, note)
                seen.setdefault((version, task["id"]), []).append(names)
                cost += usd
    report(versions, seen, score, runs, cost)
# endregion


# region: report
def report(versions: dict, seen: dict, score, runs: int, cost: float) -> None:
    """One line per task, then the totals; - means no tool call."""
    print("first tool per run: S search_plants, G get_stock, R reserve_item,"
          " O get_order, - none, ? a name not on the list")
    totals = {v: [0, 0, 0, 0] for v in versions}  # right, all, multi, unknown
    for task in PLAN["tasks"]:
        line = f"{task['id']}  {task['expected']:<14}"
        for version in versions:
            got = seen[version, task["id"]]
            marks = "".join(SHORT.get(n[0], "?") if n else "-" for n in got)
            good = sum(score(task["expected"], n) for n in got)
            line += f" {version} {marks} {good}/{runs}  "
            count = totals[version]
            count[0] += good
            count[1] += good == runs
            count[2] += sum(len(n) > 1 for n in got)
            count[3] += sum(name not in SHORT for n in got for name in n)
        print(line.rstrip())
    each = len(PLAN["tasks"])
    for label, i, whole in [("right runs", 0, each * runs),
                            ("tasks right in all runs", 1, each),
                            ("replies with two or more tool calls", 2,
                             each * runs),
                            ("tool names not on the list", 3, None)]:
        parts = [f"{v} {totals[v][i]}" + (f"/{whole}" if whole else "")
                 for v in versions]
        print(f"{label}: " + ", ".join(parts))
    calls = len(versions) * each * runs
    print(f"model calls: {calls}, US${cost:.4f} at the peak rate"
          " (an upper bound)")
# endregion


if __name__ == "__main__":
    if sys.argv[1:2] == ["--show"]:  # one tool as the model sees it (section 4.1)
        listed = asyncio.run(model_tools(VERSIONS["v2"]))
        shown = [t for t in listed if t["function"]["name"] == sys.argv[2]][0]
        for key, value in shown["function"].items():
            print(f"{key}: {value if key != 'parameters' else json.dumps(value)}")
        sys.exit()
    try:
        compare(VERSIONS)
    except ReplayMissing as missing:
        sys.exit(f"{missing}. Recorded at tag ch04: run `git checkout ch04` first.")
