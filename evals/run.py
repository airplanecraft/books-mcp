"""Runs the eval set through our host: every case five times, each run from a fresh shop and fresh servers.
Book: Chapter 13, section 13.2
Run: python -m evals.run --trial
"""
import argparse
import asyncio
import json
import subprocess
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import get_default_environment
from mcp.types import ElicitResult

from brackenfold import seed
from evals.score import case_score, load
from host.loop import run_loop
from host.servers import Toolbox

REPO = Path(__file__).resolve().parent.parent
FIXED = {"BRACKENFOLD_HANDLE_SEED": "13"}  # basket handles repeat, so runs replay


# region: checkout
def checkout(tag: str) -> Path:
    """The repository at a tag, in .state/ref-<tag>, made once by git worktree."""
    tree = REPO / ".state" / f"ref-{tag}"
    if not tree.exists():
        subprocess.run(["git", "worktree", "add", "--detach", str(tree), tag],
                       cwd=REPO, check=True, capture_output=True)
    return tree
# endregion


async def confirm(context, params) -> ElicitResult:
    """The customer confirms every form, with one fixed delivery date."""
    return ElicitResult(action="accept", content={"deliver_on": "2026-12-24"})


# region: one-run
async def one_run(plan: dict, case: dict, root: Path, servers: list[str],
                  note: str) -> dict:
    seed.build(root / ".state" / "store.db")  # ① a fresh shop every run
    toolbox = Toolbox()
    async with AsyncExitStack() as stack:
        for name in servers:  # ② fresh servers; two servers get prefixes
            start = StdioServerParameters(
                command=sys.executable, args=["-m", f"{name}.server"],
                cwd=root, env={**get_default_environment(), **FIXED})
            client = Client(start, elicitation_callback=confirm)
            await toolbox.add(name, await stack.enter_async_context(client),
                              prefix=len(servers) > 1)
        done = await run_loop([{"role": "system", "content": plan["system"]},
                               {"role": "user", "content": case["ask"]}],
                              toolbox, feature="ch13-eval", note=note)
    return {"case": case["id"], "steps": done["steps"], "usd": done["usd"],
            "calls": [{"name": c["name"], "arguments": c["arguments"]}
                      for c in done["calls"]],
            "answer": (done["answer"] or "")[:160]}
# endregion


# region: run-set
async def run_set(plan: dict, cases: list[dict], root: Path, servers: list[str],
                  label: str, runs: int = 5) -> Path:
    out = REPO / "evals" / "results" / f"{label}.jsonl"
    lines = []
    for case in cases:
        done = [await one_run(plan, case, root, servers,
                              f"{label} {case['id']} run {n}")
                for n in range(1, runs + 1)]  # ③ one after another
        lines += [json.dumps(run, ensure_ascii=False) for run in done]
        tools, args = case_score(case, done)
        print(f"{case['id']}  tools {tools}/{runs}  arguments {args}/{runs}"
              f"  {case['ask'][:44]}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
# endregion


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ref", help="a tag: the shop's server as it was there")
    parser.add_argument("--tarrowby", action="store_true", help="connect both")
    parser.add_argument("--cases", default="evals/cases.yaml")
    parser.add_argument("--trial", action="store_true", help="the 8 trial cases")
    parser.add_argument("--old", action="store_true", help="only old: true cases")
    parser.add_argument("--label", help="results file name (default from flags)")
    args = parser.parse_args()
    plan = load(args.cases)
    trial = load("evals/thresholds.yaml")["trial"] if args.trial else None
    cases = [c for c in plan["cases"] if (not trial or c["id"] in trial)
             and (not args.old or c.get("old"))]
    root = checkout(args.ref) if args.ref else REPO
    servers = ["brackenfold"] + (["tarrowby"] if args.tarrowby else [])
    label = args.label or ("trial" if args.trial else args.ref or
                           "head" + ("+tarrowby" if args.tarrowby else ""))
    out = asyncio.run(run_set(plan, cases, root, servers, label))
    print(f"{len(cases)} cases, {5 * len(cases)} runs -> {out.relative_to(REPO)}")
