"""Chapter 3 runs with no network: our client, the two protocol eras through the tap, the exercises.
Book: Chapter 3, section 3.3
Run: python -m pytest -q tests/test_ch03.py
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run(module: str) -> str:
    # The tap writes .state/wire.log in the repository (git ignores .state/).
    done = subprocess.run([sys.executable, "-m", module], cwd=REPO, env={"PATH": ""},
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_client_lists_and_calls():
    out = run("ch03.client")
    assert "protocol version: 2026-07-28" in out
    assert "structured: {'result': [\"Lavender 'Hidcote'\", \"Lavender 'Munstead'\"]}" in out


def test_two_eras_on_the_wire():
    out = run("ch03.two_eras")
    assert "mode=auto: protocol version 2026-07-28" in out
    assert "mode=legacy: protocol version 2025-11-25" in out
    assert '"method":"server/discover"' in out
    assert '"method":"notifications/initialized"' in out


def test_pinned_mode_skips_discover():
    out = run("solutions.ch03_ex3")
    assert "lines on the wire: 2" in out
    assert "server info: None" in out


def test_inspector_exercise_is_a_script():
    # solutions/ch03_ex2.sh needs Node and the Inspector, so the offline tests only read it.
    text = (REPO / "solutions" / "ch03_ex2.sh").read_text()
    assert "--tool-arg query=ros" in text and "--protocol-era modern" in text
