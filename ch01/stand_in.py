"""The same tool round trip with a stand-in model: no key, no cost, the same answer every time.
Book: Chapter 1, section 1.6
Run: python -m ch01.stand_in
"""
from ch01.first_tool import ask
from host.stand_in import FakeModel

# region: script
script = [
    {"tool_calls": [{"id": "call_1", "name": "count_stock",
                     "arguments": {"plant": "fern"}}]},
    {"text": "We have 6 ferns in stock."},
]
model = FakeModel(script)
print("answer:", ask("How many ferns do you have?", model=model))
print("requests the stand-in received:", len(model.calls))
second = model.calls[1]["messages"]
print("roles in the second request:", [message["role"] for message in second])
print("tool result sent back:", second[-1]["content"])
# endregion
