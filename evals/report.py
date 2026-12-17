"""The eval report: scores the recorded runs and holds them against the pass lines written before the run.
Book: Chapter 13, section 13.4
Run: python -m evals.report
"""
import argparse

from evals.score import case_score, load, results

GROUPS = {"ch07": "ch07", "head": "head", "+2": "head+tarrowby"}  # column -> file


# region: summary
def summary(cases: list[dict], runs: dict[str, list[dict]]) -> dict:
    """The two numbers of section 13.4, over a list of cases."""
    scores = {c["id"]: case_score(c, runs[c["id"]]) for c in cases}
    tools = [t for t, _ in scores.values()]
    args = [a for _, a in scores.values()]
    total = sum(len(runs[c["id"]]) for c in cases)
    return {"scores": scores, "accuracy": sum(tools) / total,
            "all_five": sum(t == len(runs[i]) for i, t in zip(scores, tools)),
            "at_least_once": sum(t > 0 for t in tools),
            "args_all_five": sum(a == len(runs[i]) for i, a in zip(scores, args)),
            "args_at_least_once": sum(a > 0 for a in args)}
# endregion


def verdict(ok: bool) -> str:
    return "pass" if ok else "FAIL"


# region: compare
def compare(cases: list[dict], runs: dict, lines: dict) -> None:
    old = [c for c in cases if c.get("old")]
    base, now = summary(old, runs["ch07"]), summary(old, runs["head"])
    moved = {i: (base["scores"][i][0], now["scores"][i][0])
             for i in base["scores"] if base["scores"][i] != now["scores"][i]}
    worse = [i for i, (b, h) in moved.items() if b - h >= lines["case_drop"]]
    drop = base["accuracy"] - now["accuracy"]
    print(f"regression, {len(old)} old cases: ch07 {base['accuracy']:.3f},"
          f" head {now['accuracy']:.3f}, drop {drop:+.3f}"
          f" <= {lines['accuracy_drop']} {verdict(drop <= lines['accuracy_drop'])}")
    print(f"  cases down by {lines['case_drop']}+ runs: {', '.join(worse) or 'none'}"
          f" {verdict(len(worse) <= lines['cases'])}; tools changed: "
          + (", ".join(f"{i} {b}->{h}" for i, (b, h) in moved.items()) or "none"))
# endregion


# region: more-tools
def more_tools(cases: list[dict], runs: dict, lines: dict) -> None:
    head, more = summary(cases, runs["head"]), summary(cases, runs["+2"])
    drop = head["accuracy"] - more["accuracy"]
    calls = [call["name"] for c in cases for run in runs["+2"][c["id"]]
             for call in run["calls"]]
    wrong = sum(any(call["name"] == "tarrowby__get_order" for call in run["calls"])
                for c in cases if ["get_order"] in c["tools"]
                for run in runs["+2"][c["id"]])
    print(f"more tools, 9 -> 11: head {head['accuracy']:.3f}, +tarrowby"
          f" {more['accuracy']:.3f}, drop {drop:+.3f}"
          f" <= {lines['accuracy_drop']} {verdict(drop <= lines['accuracy_drop'])}")
    print(f"  shop orders asked of tarrowby__get_order: {wrong} runs"
          f" <= {lines['wrong_get_order']} {verdict(wrong <= lines['wrong_get_order'])};"
          f" calls to Tarrowby tools: {sum(n.startswith('tarrowby__') for n in calls)}")
# endregion


def main(thresholds: str) -> None:
    cases, lines = load("evals/cases.yaml")["cases"], load(thresholds)
    runs = {col: results(f"evals/results/{name}.jsonl") for col, name in GROUPS.items()}
    print("case  ch07  head  +2    (right tools/right arguments, of 5 runs)")
    for case in cases:
        cells = [("%d/%d" % case_score(case, runs[col][case["id"]]))
                 if case["id"] in runs[col] else " -" for col in GROUPS]
        print(f"{case['id']}   " + "   ".join(cells) + f"   {case['ask'][:38]}")
    head, want = summary(cases, runs["head"]), lines["head"]
    print(f"head, 40 cases, 9 tools: tool selection accuracy {head['accuracy']:.3f}"
          f" >= {want['accuracy']} {verdict(head['accuracy'] >= want['accuracy'])}")
    for key in ("all_five", "at_least_once", "args_all_five"):
        print(f"  {key.replace('_', ' ')}: {head[key]}/40 >= {want[key]}"
              f" {verdict(head[key] >= want[key])}")
    print(f"  args at least once: {head['args_at_least_once']}/40 (no line)")
    compare(cases, runs, lines["regression"])
    more_tools(cases, runs, lines["more_tools"])
    every = [run for col in GROUPS for case in runs[col].values() for run in case]
    print(f"cost: {len(every)} runs, {sum(r['steps'] for r in every)} model calls,"
          f" US${sum(r['usd'] for r in every):.4f} (peak rate, an upper bound)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--thresholds", default="evals/thresholds.yaml")
    main(parser.parse_args().thresholds)
