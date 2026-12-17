"""Chapter 1 runs offline: the recorded calls replay, and the stand-in round trip has the right shape.
Book: Chapter 1, section 1.6
Run: python -m pytest -q tests/test_ch01.py
"""
import subprocess
import sys
from pathlib import Path

from ch01.first_tool import count_stock

REPO = Path(__file__).resolve().parent.parent


def run(module: str) -> str:
    env = {"OFFLINE": "1", "PATH": ""}  # no key, no MCP_CHAPTER: replay finds its folder
    done = subprocess.run([sys.executable, "-m", module], cwd=REPO, env=env,
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_count_stock_reads_the_shelf():
    assert count_stock("Lavender") == 14
    assert count_stock("orchid") == 0


def test_hello_replays_offline():
    assert run("ch01.hello").startswith("text: A garden shop sells")


def test_first_tool_replays_offline():
    assert 'tool call: count_stock {"plant": "lavender"}' in run("ch01.first_tool")


def test_stand_in_round_trip():
    out = run("ch01.stand_in")
    assert "roles in the second request: ['user', 'assistant', 'tool']" in out
