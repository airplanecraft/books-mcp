"""Runs every reference answer listed in tests/solutions.yaml, offline.
Book: Chapter 1, section 1.6
Run: python -m pytest -q tests/test_solutions.py
"""
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
LISTED = yaml.safe_load((REPO / "tests" / "solutions.yaml").read_text())["solutions"] or []


@pytest.mark.parametrize("entry", LISTED, ids=[entry["path"] for entry in LISTED])
def test_solution_runs_offline(entry):
    assert (REPO / entry["path"]).exists()
    command = [sys.executable, *entry["run"].split()]
    done = subprocess.run(command, cwd=REPO, env={"OFFLINE": "1", "PATH": ""}, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    assert entry.get("expect", "") in done.stdout
