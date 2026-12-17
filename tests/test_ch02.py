"""Chapter 2 runs with no network: the server answers each order of section 2.5 as the book shows.
Book: Chapter 2, section 2.5
Run: python -m pytest -q tests/test_ch02.py
"""
import subprocess
import sys
from pathlib import Path

from ch02.server import search_plants

REPO = Path(__file__).resolve().parent.parent


def talk(*arguments: str) -> subprocess.CompletedProcess:
    done = subprocess.run([sys.executable, "-m", "ch02.talk_raw", *arguments], cwd=REPO,
                          env={"PATH": ""}, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return done


def test_search_plants_is_a_plain_function():
    assert search_plants("LAV") == ["Lavender 'Hidcote'", "Lavender 'Munstead'"]


def test_first_try_without_envelope():
    out = talk("first-try").stdout
    assert '"code":-32601,"message":"Method not found","data":"server/discover"' in out
    assert '"code":-32602,"message":"Invalid request parameters","data":""' in out


def test_envelope_then_long_message():
    out = talk("envelope").stdout
    assert out.count('"resultType":"complete"') == 3
    assert "params._meta must be an object carrying the required" in out


def test_first_message_decides_the_connection():
    out = talk("too-late").stdout
    assert '"code":-32600,"message":"this connection serves the handshake protocol era' in out


def test_print_lands_on_the_wire_at_exit():
    out = talk("envelope", "--server", "ch02.broken_print").stdout
    assert out.splitlines()[-1] == "<<< searching lav"


def test_logging_to_stderr_keeps_the_wire_clean():
    done = talk("envelope", "--server", "solutions.ch02_ex4")
    assert "searching" not in done.stdout
    assert "searching lav" in done.stderr
