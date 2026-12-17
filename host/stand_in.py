"""A stand-in model: answers from a script, so tests run offline and give the same result every time.
Book: Chapter 1, section 1.6
Run: python -m ch01.stand_in
"""


# region: fake-model
class FakeModel:
    """Each call returns the next step of the script, shaped like complete()."""

    def __init__(self, script: list[dict]) -> None:
        self.script = list(script)
        self.calls: list[dict] = []

    def complete(self, messages: list[dict], tools: list[dict] | None) -> dict:
        self.calls.append({"messages": messages, "tools": tools})
        if not self.script:
            raise RuntimeError("the stand-in model has no reply left")
        step = self.script.pop(0)
        return {
            "text": step.get("text", ""),
            "tool_calls": step.get("tool_calls", []),
            "model": "stand-in",
            "usage": {"in": 0, "out": 0, "cached": 0},
            "usd": 0.0,
            "retries": 0,
            "finish": "tool_calls" if step.get("tool_calls") else "stop",
        }
# endregion


def default_model() -> FakeModel:
    """MCP_MODEL=stand-in: one fixed reply, for trying a script without a key."""
    return FakeModel([{"text": "(stand-in model) no real model was called."}] * 1000)
