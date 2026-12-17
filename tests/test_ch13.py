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
