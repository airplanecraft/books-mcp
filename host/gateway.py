"""The thin model gateway: every model call in this repository goes through complete().
Book: Chapter 1, section 1.4
Run: python -m ch01.hello
"""
import http.client
import json
import os
import ssl
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from common import env_value, offline
from host import ledger, replay, stand_in

URL = os.environ.get("MCP_API_URL", "https://api.deepseek.com/chat/completions")
MAX_RETRIES = 4
NO_RETRY = {400, 401, 402, 403, 404, 422}  # the request itself is wrong
_slots = threading.BoundedSemaphore(4)  # at most four calls in flight
_TLS = ssl.create_default_context(cafile=next(Path("/etc/ssl").glob("cert.pem"), None))


class GatewayError(RuntimeError):
    """The call failed for good: a 4xx answer, or every retry used up."""


def _post(body: dict, key: str) -> dict:
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + key}
    request = urllib.request.Request(URL, data=data, method="POST", headers=headers)
    with _slots, urllib.request.urlopen(request, timeout=120, context=_TLS) as reply:
        return json.loads(reply.read())


def _parse(response: dict, model: str, retries: int) -> dict:
    usage = response.get("usage", {})
    prompt, out = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
    cached = usage.get("prompt_cache_hit_tokens", 0) or 0
    message = response["choices"][0]["message"]
    calls = []
    for call in message.get("tool_calls") or []:
        try:
            arguments = json.loads(call["function"]["arguments"] or "{}")
        except ValueError:  # the model wrote broken JSON: keep it, do not crash
            arguments = {"_unparsed": call["function"]["arguments"]}
        calls.append({"id": call["id"], "name": call["function"]["name"], "arguments": arguments})
    return {"text": message.get("content") or "", "tool_calls": calls,
            "model": response.get("model", model), "usage": {"in": prompt, "out": out, "cached": cached},
            "usd": ledger.cost(model, prompt, cached, out), "retries": retries,
            "finish": response["choices"][0].get("finish_reason")}


# region: complete
def complete(messages: list[dict], tools: list[dict] | None = None, *,
             feature: str, model: str | stand_in.FakeModel = "deepseek-flash",
             temperature: float = 0.0, max_tokens: int = 1024,
             note: str = "") -> dict:
    """One chat completion, thinking off: text, tool_calls, usage, usd."""
    if isinstance(model, stand_in.FakeModel):
        return model.complete(messages, tools)
    if os.environ.get("MCP_MODEL") == "stand-in":
        return stand_in.default_model().complete(messages, tools)
    body = {"model": model, "messages": messages, "max_tokens": max_tokens,
            "temperature": temperature,
            "thinking": {"type": "disabled"}}  # thinking off, always
    if tools:
        body["tools"] = tools
    if offline():
        return _parse(replay.load(body), model, retries=0)
    return _call(body, model, feature, note)
# endregion


def _failed(feature: str, model: str, note: str, failure: str) -> str:
    """A failed attempt is written too, with usd 0, so the ledger shows every try."""
    ledger.record({"feature": feature, "model": model, "in": 0, "out": 0, "cached": 0,
                   "usd": 0.0, "note": f"{note} error {failure}".strip()})
    return failure


def _reason(error: urllib.error.HTTPError) -> str:  # the API's own words
    text = error.read().decode("utf-8", "replace")
    try:
        return json.loads(text)["error"]["message"]
    except (ValueError, KeyError, TypeError):  # not the usual JSON shape
        return text[:300]


def _call(body: dict, model: str, feature: str, note: str) -> dict:
    ledger.guard()
    key = env_value("DEEPSEEK_API_KEY")
    if not key:
        raise GatewayError("DEEPSEEK_API_KEY is not set: put it in .env, or use OFFLINE=1")
    failure = ""
    for attempt in range(MAX_RETRIES + 1):
        start = time.time()
        try:
            response = _post(body, key)
        except urllib.error.HTTPError as error:
            failure = _failed(feature, model, note, f"HTTP {error.code}")
            if error.code in NO_RETRY:  # keep the API's own words (chapter 6)
                failure += ": " + _reason(error)
                if os.environ.get("MCP_RECORD") == "1":  # replay the refusal too
                    replay.save(body, {"error": failure})
                raise GatewayError(failure) from None
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as error:
            failure = _failed(feature, model, note, type(error).__name__)
        else:
            result = _parse(response, model, retries=attempt)
            ledger.record({"feature": feature, "model": model, "served": response.get("model"),
                           **result["usage"], "usd": round(result["usd"], 8),
                           "ms": int((time.time() - start) * 1000), "retries": attempt, "note": note})
            if os.environ.get("MCP_RECORD") == "1":
                replay.save(body, response)
            return result
        if attempt < MAX_RETRIES:  # no wait after the last attempt
            time.sleep(min(30, 2 ** attempt))
    raise GatewayError(f"gave up after {MAX_RETRIES} retries: {failure}")
