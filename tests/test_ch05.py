"""Chapter 5 runs with no network: care notes as resources, links from search_plants, the prompt, completion.
Book: Chapter 5, section 5.2
Run: python -m pytest -q tests/test_ch05.py
"""
import subprocess
import sys
from pathlib import Path

import pytest
from mcp.server.mcpserver.exceptions import ResourceNotFoundError
from mcp.shared.exceptions import MCPError

from brackenfold import prompts, resources, store

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def shop(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")  # a fresh fictional shop


def run(*args: str) -> str:
    done = subprocess.run([sys.executable, "-m", *args], cwd=REPO, env={"PATH": "", "OFFLINE": "1"},
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_thirty_notes_all_marked_fictional():
    notes = sorted(resources.CARE.glob("*.md"))
    assert len(notes) == 30
    assert all("Fictional care notes, not horticultural advice." in n.read_text() for n in notes)


def test_template_reads_any_catalogue_plant(shop):
    assert resources.care_note("DEL-ELA").startswith("# Delphinium (DEL-ELA)")
    assert "No written care note yet" in resources.care_note("DEL-ELA")
    with pytest.raises(ResourceNotFoundError):
        resources.care_note("NOPE-00")


def test_prompt_checks_its_arguments():
    text = prompts.seasonal_plan("full sun", "chalk", "spring")[0].content.text
    assert text.startswith("Plan the spring jobs")
    with pytest.raises(MCPError, match="soil must be one of"):
        prompts.seasonal_plan("full sun", "peat", "spring")


def test_scripts():
    assert "resources: 30" in run("ch05.read_care")
    assert "DRY-FIL care: listed False" in run("ch05.links")
    assert "error -32603: Internal server error" in run("ch05.prompt_menu")
    assert "sun='sha' -> ['partial shade', 'full shade']" in run("ch05.complete")
    assert "-32602 'Unknown resource: brackenfold://stores/hours'" in run("ch05.missing")
    assert "paged, looped: 5 resources in 3 calls" in run("ch05.pages")
