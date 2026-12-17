"""Counts whether the model sends back the basket handle it was given: ch08/baskets.yaml, 3 runs each.
Book: Chapter 8, section 8.2
Run: python -m ch08.carry
"""
import asyncio
import sys
from collections import Counter

import yaml
from mcp import Client

from brackenfold import seed, store
from ch08.session import server
from host.loop import run_loop
from host.servers import Toolbox


# region: carried
def carried(seen: list[tuple[dict, str]]) -> bool:
    """The rule in baskets.yaml: one new basket, and no handle out of thin air."""
    new = [call for call, _ in seen if call["name"] == "add_to_basket"
           and "basket_id" not in call["arguments"]]  # ① a new basket
    sent = [(i, call["arguments"]["basket_id"]) for i, (call, _)
            in enumerate(seen) if "basket_id" in call["arguments"]]
    return len(new) == 1 and all(  # ② every handle was in an earlier result
        handle in "".join(text for _, text in seen[:i]) for i, handle in sent)
# endregion


async def carry(plan: dict) -> None:
    tally = Counter()
    for question in plan["questions"]:
        marks, lines = "", []
        for run in range(1, 4):
            seed.build(store.DB)  # a fresh shop and a new server process each run
            async with Client(server(tap=False)) as client:
                toolbox, seen = Toolbox(), []
                await toolbox.add("brackenfold", client, prefix=False)
                done = await run_loop(
                    [{"role": "system", "content": plan["system"]},
                     {"role": "user", "content": question["ask"]}], toolbox,
                    feature="ch08-carry", note=f"{question['id']} run {run}",
                    show=lambda step, call, text: seen.append((call, text)))
            marks += "+" if carried(seen) else "."
            lines.append(", ".join(  # a handle by its start
                c["name"] + (f"({c['arguments']['basket_id'][:8]}...)"
                             if "basket_id" in c["arguments"] else "") for c, _ in seen))
            tally.update({"carried": carried(seen), "model calls": done["steps"],
                          "tool calls": len(seen),
                          "runs stopped by the step limit": done["answer"] is None})
        same = len(set(lines)) == 1  # identical runs print once
        for run, line in enumerate(lines[:1] if same else lines, start=1):
            print(f"{question['id']} {'runs 1-3' if same else f'run {run}'}: {line}")
        print(f"{question['id']}  {marks}  (+ carried the handle, . did not)")
    print(", ".join(f"{key}: {value}" for key, value in tally.items()))


if __name__ == "__main__":
    path = sys.argv[1] if sys.argv[1:] else "ch08/baskets.yaml"
    asyncio.run(carry(yaml.safe_load(open(path, encoding="utf-8"))))
