"""Counts what happens over repeated runs: 30 questions x 3 runs on the shop's tools.
Book: Chapter 6, section 6.6
Run: python -m ch06.count
"""
import asyncio
import sys
from collections import Counter
from contextlib import AsyncExitStack
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from brackenfold import seed, store
from ch06.ask import BOTH
from host.loop import run_loop
from host.servers import open_toolbox

# region: judge
def judge(question: dict, names: set[str]) -> bool:
    """The rule in questions.yaml, written before the first run."""
    groups = question["expected"]
    listed = {name for group in groups for name in group}
    listed |= set(question.get("allow", []))
    return all(names & set(group) for group in groups) and names <= listed
# endregion


# region: count-run
def count_run(done: dict, schemas: dict, tally: Counter) -> None:
    """Add one run's raw counts to the tally."""
    calls = done["calls"]
    known = [c for c in calls if c["name"] in schemas]
    per_reply = Counter(call["step"] for call in calls)
    tally.update({
        "tool calls": len(calls), "model calls": done["steps"],
        "names not on the list": len(calls) - len(known),
        "arguments that fail the schema": sum(  # ①
            not schemas[c["name"]].is_valid(c["arguments"]) for c in known),
        "replies with 2+ tool calls": sum(n > 1 for n in per_reply.values()),
        "runs stopped by the step limit": done["answer"] is None})  # ②
# endregion


# region: count
async def count(plan: dict, runs: int = 3) -> Counter:
    tally = Counter()
    servers = {name: BOTH[name] for name in plan["servers"]}  # ③
    async with AsyncExitStack() as stack:
        toolbox = await open_toolbox(stack, servers)
        schemas = {name: Draft202012Validator(tool.input_schema)
                   for name, (_, tool) in toolbox.routes.items()}
        for question in plan["questions"]:
            marks = ""
            for run in range(1, runs + 1):
                seed.build(store.DB)  # ④ every run starts from the same shop
                messages = [{"role": "system", "content": plan["system"]},
                            {"role": "user", "content": question["ask"]}]
                done = await run_loop(messages, toolbox, feature="ch06-count",
                                      note=f"{question['id']} run {run}",
                                      step_limit=plan.get("limit", 6))
                right = judge(question, {call["name"] for call in done["calls"]})
                marks += "+" if right else "."
                tally.update({"right runs": right, "usd": done["usd"]})
                count_run(done, schemas, tally)
            tally["questions right in every run"] += marks == "+" * runs
            print(f"{question['id']}  {marks}  {question['ask'][:60]}")
    return tally
# endregion


if __name__ == "__main__":  # section 6.4 runs ch06/two_servers.yaml
    path = Path(sys.argv[1] if sys.argv[1:] else "ch06/questions.yaml")
    plan = yaml.safe_load(path.read_text(encoding="utf-8"))
    tally = asyncio.run(count(plan))
    print(f"runs: {3 * len(plan['questions'])}")
    for key, value in sorted(tally.items()):  # usd: peak rate, an upper bound
        print(f"{key}: {round(value, 4)}")
