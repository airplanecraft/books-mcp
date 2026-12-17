"""Unit tests of the ledger, the replay key and the stand-in model.
Book: Chapter 1, section 1.4
Run: python -m pytest -q tests/test_ledger.py
"""
import pytest

from common import env_value
from host import ledger, replay, stand_in


def test_cost_bills_the_peak_rate():
    assert ledger.cost("deepseek-flash", 1_000_000, 0, 0) == pytest.approx(0.3)
    assert ledger.cost("deepseek-flash", 1_000_000, 1_000_000, 1_000_000) == pytest.approx(1.206)
    assert ledger.cost("something-new", 1_000_000, 0, 0) == pytest.approx(1.32)


def test_spent_adds_every_line_and_rows_carry_the_chapter(monkeypatch):
    monkeypatch.setenv("MCP_CHAPTER", "01")
    ledger.record({"feature": "a", "usd": 0.25})
    ledger.record({"feature": "b", "usd": 0.5})
    assert ledger.spent() == pytest.approx(0.75)
    assert '"chapter": "01"' in ledger.usage_file().read_text()


def test_env_value_reads_the_env_file(isolated, monkeypatch):
    env_file = isolated / "test.env"
    env_file.write_text("OTHER=x\nDEEPSEEK_API_KEY=from-file\n")
    monkeypatch.setenv("MCP_ENV_FILE", str(env_file))
    assert env_value("DEEPSEEK_API_KEY") == "from-file"
    monkeypatch.setenv("DEEPSEEK_API_KEY", "from-environment")
    assert env_value("DEEPSEEK_API_KEY") == "from-environment"


def test_replay_key_ignores_key_order_and_missing_is_an_error():
    assert replay.request_key({"a": 1, "b": 2}) == replay.request_key({"b": 2, "a": 1})
    with pytest.raises(replay.ReplayMissing):
        replay.load({"model": "deepseek-flash", "messages": []})


def test_stand_in_follows_its_script_then_stops():
    fake = stand_in.FakeModel([{"text": "one"}, {"tool_calls": [{"id": "c", "name": "n", "arguments": {}}]}])
    assert fake.complete([], None)["text"] == "one"
    assert fake.complete([], None)["finish"] == "tool_calls"
    with pytest.raises(RuntimeError, match="no reply left"):
        fake.complete([], None)
