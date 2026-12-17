"""Chapter 13: the scoring rule of the eval set, and one eval run with the stand-in model.
Book: Chapter 13, section 13.4
Run: python -m pytest -q tests/test_ch13.py
"""
import pytest

from evals.run import REPO, one_run
from evals.score import args_right, case_score, tools_right

CASE = {"id": "x", "tools": [["search_plants"], ["get_stock"]],
        "args": {"get_stock": {"sku": "ros-off"}}}
SEARCH = {"name": "search_plants", "arguments": {"query": "rosemary"}}


def stock(sku: str, prefix: str = "") -> dict:
    return {"name": prefix + "get_stock", "arguments": {"sku": sku}}


def test_both_groups_and_nothing_else():
    assert tools_right(CASE, [SEARCH, stock("ROS-OFF")])
    assert not tools_right(CASE, [stock("ROS-OFF")])  # no search
    assert not tools_right(CASE, [SEARCH, stock("ROS-OFF"), {"name": "reserve_item"}])
    assert tools_right({"tools": []}, []) and not tools_right({"tools": []}, [SEARCH])


def test_arguments_and_prefixes():
    assert args_right(CASE, [SEARCH, stock("LAV-HID"), stock("ROS-OFF")])
    assert not args_right(CASE, [SEARCH, stock("LAV-HID")])
    shop = [dict(SEARCH, name="brackenfold__search_plants"),
            stock("ROS-OFF", "brackenfold__")]
    assert case_score(CASE, [{"calls": shop}, {"calls": [stock("ROS-OFF", "tarrowby__")]}]) == (1, 1)


@pytest.mark.anyio
async def test_one_run_with_the_stand_in(monkeypatch):
    monkeypatch.setenv("MCP_MODEL", "stand-in")  # no key, no model call
    plan = {"system": "You help a garden shop."}
    run = await one_run(plan, {"id": "c28", "ask": "Opening hours?"}, REPO,
                        ["brackenfold", "tarrowby"], "test")
    assert (run["calls"], run["steps"], run["usd"]) == ([], 1, 0.0)
    assert run["answer"].startswith("(stand-in model)")


def test_case_design_exercises():
    from evals.score import load
    shop = load("solutions/ch13_ex1.yaml")["cases"]
    courier = load("solutions/ch13_ex3.yaml")["cases"]
    assert len({c["id"] for c in shop + courier}) == 10
    assert shop[0]["tools"] == [["reserve_item"]]
    assert shop[1]["tools"] == [["add_to_basket"]]
    assert courier[0]["tools"] == [["tarrowby__get_order"]]
    for case in shop + courier:
        calls = [{"name": group[0], "arguments": case.get("args", {}).get(group[0], {})}
                 for group in case["tools"]]
        assert args_right(case, calls)


def test_rescored_threshold(capsys):
    from evals.report import main
    main("solutions/ch13_ex2.yaml")
    assert "at least once: 39/40 >= 40 FAIL" in capsys.readouterr().out
