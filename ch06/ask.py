"""One question through our own host: the shop's server alone, or both servers with prefixes.
Book: Chapter 6, section 6.3
Run: python -m ch06.ask
"""
import argparse
import asyncio
import sys
from contextlib import AsyncExitStack

from host.adapter import strict_mode
from host.context import first_messages
from host.gateway import GatewayError
from host.loop import print_step, run_loop
from host.replay import ReplayMissing
from host.servers import first_error, open_toolbox

SHOP = {"brackenfold": "brackenfold.server"}
BOTH = {**SHOP, "tarrowby": "tarrowby.server"}
SYSTEM = ("You help the customers of Brackenfold Garden Supply, a garden shop"
          " with two stores, Harlow Road and Millbeck. Use the tools; do not"
          " guess. Keep answers short.")
PLAN = ("seasonal_plan", {"sun": "partial shade", "soil": "clay",
                          "season": "autumn"})  # as in chapter 5


# region: ask
async def ask(question: str, servers: dict, args: argparse.Namespace) -> None:
    async with AsyncExitStack() as stack:
        toolbox = await open_toolbox(stack, servers, args.separator)  # ①
        print("tools:", ", ".join(toolbox.routes))
        for tool in toolbox.model_tools if args.strict else []:
            strict_mode(tool, fixed=args.strict == "fixed")  # section 6.7
        messages = await first_messages(  # section 6.5
            toolbox.clients["brackenfold"], SYSTEM, question,
            PLAN if args.prompt else None, args.attach)
        done = await run_loop(messages, toolbox, step_limit=args.limit,
                              feature="ch06-ask", show=print_step)  # ②
        print(f"model calls: {done['steps']}, tool calls:", len(done["calls"]))
        print("answer:", done["answer"] or "(none: stopped by the step limit)")
# endregion


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("question", nargs="?",
                        default="Is rosemary or catmint in stock at Millbeck?")
    parser.add_argument("--two", action="store_true", help="both servers")
    parser.add_argument("--limit", type=int, default=6, help="step limit")
    parser.add_argument("--separator", default="__", help="'' for no prefix")
    parser.add_argument("--strict", choices=["raw", "fixed"])
    parser.add_argument("--prompt", action="store_true", help="seasonal_plan")
    parser.add_argument("--attach", default="", help="a resource URI")
    args = parser.parse_args()
    try:
        asyncio.run(ask(args.question, BOTH if args.two else SHOP, args))
    except* (GatewayError, ValueError) as group:  # the client wraps errors
        print(f"{type(first_error(group)).__name__}: {first_error(group)}")
    except* ReplayMissing as group:
        sys.exit(f"{first_error(group)}. Recorded at tag ch06: check it out.")
