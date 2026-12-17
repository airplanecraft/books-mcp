"""Exercise 1.3: a test with the stand-in model; a plant the shop does not have gives 0.
Book: Chapter 1, section 1.10
Run: python -m pytest -q solutions/ch01_ex3.py
"""
from ch01.first_tool import ask
from host.stand_in import FakeModel


def test_unknown_plant_sends_back_zero():
    model = FakeModel([
        {"tool_calls": [{"id": "call_1", "name": "count_stock",
                         "arguments": {"plant": "orchid"}}]},
        {"text": "We have no orchids."},
    ])
    assert ask("Any orchids?", model=model) == "We have no orchids."
    sent_back = model.calls[1]["messages"][-1]
    assert sent_back == {"role": "tool", "tool_call_id": "call_1", "content": "0"}
