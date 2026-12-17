"""The agent loop: ask the model, run the tools it asks for, send the results back, up to a step limit.
Book: Chapter 6, section 6.3
Run: python -m ch06.ask
"""
import asyncio
import json
from collections.abc import Callable

from host.gateway import complete
from host.servers import Toolbox


# region: assistant-turn
def assistant_turn(reply: dict) -> dict:
    """The model's reply, rebuilt as a message for the next request."""
    asked = [{"id": call["id"], "type": "function", "function": {
        "name": call["name"], "arguments": json.dumps(call["arguments"])}}
        for call in reply["tool_calls"]]
    return {"role": "assistant", "content": reply["text"], "tool_calls": asked}
# endregion


# region: run-loop
async def run_loop(messages: list[dict], toolbox: Toolbox, *,
                   step_limit: int = 6, feature: str, note: str = "",
                   show: Callable | None = None) -> dict:
    """Model, tools, model, ... until a plain answer or the step limit."""
    calls, usd = [], 0.0
    for step in range(1, step_limit + 1):  # ① the step limit
        reply = await asyncio.to_thread(complete, messages, toolbox.model_tools,
                                        feature=feature, note=note)
        usd += reply["usd"]
        if not reply["tool_calls"]:  # ② a plain answer ends the loop
            return {"answer": reply["text"], "steps": step, "calls": calls,
                    "usd": usd}
        messages.append(assistant_turn(reply))
        for call in reply["tool_calls"]:  # ③ one result per tool_call_id
            content = await toolbox.call(call["name"], call["arguments"])
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": content})
            calls.append({"step": step, **call})
            if show:
                show(step, call, content)
    return {"answer": None, "steps": step_limit, "calls": calls,
            "usd": usd}  # ④ stopped by the limit
# endregion


def print_step(step: int, call: dict, content: str) -> None:
    """Show one tool call and the start of its result (for the demos)."""
    print(f"step {step}: {call['name']} {json.dumps(call['arguments'])}")
    print(f"   -> {content[:150]}")
