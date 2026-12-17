"""Unit tests of the gateway: the request it sends, tool calls, retries, the key, the stop line, replay.
Book: Chapter 1, section 1.4
Run: python -m pytest -q tests/test_gateway.py
"""
import json
import urllib.error

import pytest

from host import gateway, ledger, stand_in


def reply(text="hi", calls=None, prompt=100, cached=40, out=10):
    message = {"content": text, "tool_calls": calls}
    usage = {"prompt_tokens": prompt, "completion_tokens": out, "prompt_cache_hit_tokens": cached}
    return {"model": "deepseek-flash", "choices": [{"message": message, "finish_reason": "stop"}],
            "usage": usage}


@pytest.fixture
def sent(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test")
    bodies, answers = [], []

    def fake_post(body, key):
        bodies.append(body)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(gateway, "_post", fake_post)
    return bodies, answers


def rows():
    return [json.loads(line) for line in ledger.usage_file().read_text().splitlines()]


def test_body_has_thinking_off_and_temperature_zero(sent):
    bodies, answers = sent
    answers.append(reply())
    result = gateway.complete([{"role": "user", "content": "hello"}], feature="t")
    assert bodies[0]["thinking"] == {"type": "disabled"} and bodies[0]["temperature"] == 0.0
    assert "tools" not in bodies[0] and result["text"] == "hi"
    assert result["usage"] == {"in": 100, "out": 10, "cached": 40}
    assert rows()[0]["usd"] == round(ledger.cost("deepseek-flash", 100, 40, 10), 8)


def test_tool_calls_are_parsed_and_broken_json_is_kept(sent):
    bodies, answers = sent
    calls = [{"id": "c1", "function": {"name": "count_stock", "arguments": '{"sku": "LAV-1"}'}},
             {"id": "c2", "function": {"name": "count_stock", "arguments": '{"sku": '}}]
    answers.append(reply(text=None, calls=calls))
    tools = [{"type": "function", "function": {"name": "count_stock", "parameters": {}}}]
    result = gateway.complete([], tools, feature="t")
    assert bodies[0]["tools"] == tools
    assert result["tool_calls"][0] == {"id": "c1", "name": "count_stock", "arguments": {"sku": "LAV-1"}}
    assert result["tool_calls"][1]["arguments"] == {"_unparsed": '{"sku": '}


def test_timeouts_are_retried_and_every_attempt_is_written(sent):
    _, answers = sent
    answers += [urllib.error.URLError("reset"), TimeoutError(), reply()]
    assert gateway.complete([], feature="t")["retries"] == 2
    assert [row["usd"] == 0.0 for row in rows()] == [True, True, False]


def test_a_400_is_not_retried(sent):
    _, answers = sent
    answers += [urllib.error.HTTPError(gateway.URL, 400, "bad", {}, None), reply()]
    with pytest.raises(gateway.GatewayError, match="HTTP 400"):
        gateway.complete([], feature="t")
    assert len(rows()) == 1 and len(answers) == 1


def test_no_key_is_a_clear_error(monkeypatch):
    monkeypatch.setattr(gateway, "_post", lambda body, key: pytest.fail("must not call"))
    with pytest.raises(gateway.GatewayError, match="DEEPSEEK_API_KEY is not set"):
        gateway.complete([], feature="t")


def test_the_stop_line_counts_the_whole_ledger(sent, monkeypatch):
    bodies, _ = sent
    ledger.record({"feature": "earlier", "usd": 23.5})
    monkeypatch.setenv("MCP_STOP_USD", "23.5")
    with pytest.raises(ledger.BudgetStop):
        gateway.complete([], feature="t")
    assert bodies == []


def test_stand_in_model_never_calls_the_network(monkeypatch):
    monkeypatch.setattr(gateway, "_post", lambda body, key: pytest.fail("must not call"))
    fake = stand_in.FakeModel([{"text": "scripted"}])
    assert gateway.complete([], feature="t", model=fake)["text"] == "scripted"
    monkeypatch.setenv("MCP_MODEL", "stand-in")
    assert gateway.complete([], feature="t")["text"].startswith("(stand-in model)")


def test_record_then_replay_offline(sent, monkeypatch):
    bodies, answers = sent
    answers.append(reply(text="recorded"))
    monkeypatch.setenv("MCP_RECORD", "1")
    first = gateway.complete([{"role": "user", "content": "q"}], feature="t")
    monkeypatch.setenv("OFFLINE", "1")
    again = gateway.complete([{"role": "user", "content": "q"}], feature="t")
    assert again["text"] == first["text"] == "recorded"
    assert len(bodies) == 1 and len(rows()) == 1


def test_every_attempt_fails_then_gives_up_without_a_last_wait(sent, monkeypatch):
    waits = []
    monkeypatch.setattr(gateway.time, "sleep", waits.append)
    bodies, answers = sent
    answers.extend([urllib.error.HTTPError(gateway.URL, 503, "busy", {}, None)] * 5)
    with pytest.raises(gateway.GatewayError, match="gave up after 4 retries: HTTP 503"):
        gateway.complete([{"role": "user", "content": "hi"}], feature="t")
    assert waits == [1, 2, 4, 8]
