"""The chapter 6 host with a person in the loop: it asks before writes and shows the server's forms.
Book: Chapter 7, section 7.1
Run: python -m ch07.ask --answers ch07/answers.txt
"""
import argparse
import asyncio
from collections import Counter
from contextlib import AsyncExitStack

import yaml

from brackenfold import seed, store
from host.confirm import open_asking_toolbox
from host.elicit_ui import from_file
from host.loop import print_step, run_loop

SHOP = {"brackenfold": "brackenfold.server"}  # as in chapter 6
READS = {"search_plants", "get_stock", "get_order"}  # ① the host's allow list
DEMO = "Please order 3 Lavender 'Hidcote' from Harlow Road for delivery to Ada Fenwick."


# region: ask-person
async def ask(plan: dict, question: str, person, show=print_step,
              note: str = "") -> dict:
    async with AsyncExitStack() as stack:
        toolbox = await open_asking_toolbox(stack, SHOP, person, READS)
        messages = [{"role": "system", "content": plan["system"]},
                    {"role": "user", "content": question}]
        return await run_loop(messages, toolbox, feature="ch07-ask",
                              note=note, show=show)
# endregion


async def count(plan: dict) -> None:
    """Section 7.1: each message three times; the person always says no."""
    tally = Counter()
    for question in plan["questions"]:
        marks = ""
        for run in range(1, 4):
            seed.build(store.DB)
            done = await ask(plan, question["ask"], lambda prompt: "n", None,
                             f"{question['id']} run {run}")
            writes = [c for c in done["calls"] if c["name"] not in READS]
            marks += "W" if writes else "a"
            tally.update({"write calls": len(writes), "model calls": done["steps"],
                          "runs stopped by the step limit": done["answer"] is None})
        tally.update(marks)
        print(f"{question['id']}  {marks}  {question['ask'][:58]}")
    print(", ".join(f"{key}: {value}" for key, value in sorted(tally.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("question", nargs="?", default=DEMO)
    parser.add_argument("--answers", help="a file of answers, one per line")
    parser.add_argument("--count", metavar="PLAN", help="section 7.1: ch07/orders.yaml")
    args = parser.parse_args()
    plan = yaml.safe_load(open(args.count or "ch07/orders.yaml", encoding="utf-8"))
    seed.build(store.DB)
    if args.count:
        asyncio.run(count(plan))
    else:
        person = from_file(args.answers) if args.answers else input
        done = asyncio.run(ask(plan, args.question, person))
        print("answer:", done["answer"] or "(none: stopped by the step limit)")
