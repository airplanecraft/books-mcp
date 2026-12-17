"""A first tool call: the model asks for count_stock, our code runs it and sends the result back.
Book: Chapter 1, section 1.5
Run: python -m ch01.first_tool
"""
import json

from host.gateway import complete
from host.stand_in import FakeModel

# region: count-stock
STOCK = {"lavender": 14, "rosemary": 0, "fern": 6}  # a made-up shelf


def count_stock(plant: str) -> int:
    """How many of this plant the shop has; 0 when it has none."""
    return STOCK.get(plant.lower(), 0)
# endregion


# region: stock-tool
STOCK_TOOL = {"type": "function", "function": {
    "name": "count_stock",
    "description": "Count how many plants of one kind the shop has in stock.",
    "parameters": {"type": "object", "required": ["plant"], "properties": {
        "plant": {"type": "string",
                  "description": "Plant name, e.g. lavender"}}}}}
# endregion


# region: ask
def ask(question: str, model: str | FakeModel = "deepseek-flash") -> str:
    messages = [{"role": "user", "content": question}]
    reply = complete(messages, tools=[STOCK_TOOL], model=model,
                     feature="ch01-tool")  # ①
    if not reply["tool_calls"]:
        return reply["text"]  # ② the model answered without a tool
    asked = []
    for call in reply["tool_calls"]:
        arguments = json.dumps(call["arguments"])
        asked.append({"id": call["id"], "type": "function",
                      "function": {"name": call["name"], "arguments": arguments}})
    messages.append({"role": "assistant", "content": reply["text"],
                     "tool_calls": asked})  # ③ the model's request, rebuilt
    for call in reply["tool_calls"]:
        print("tool call:", call["name"], json.dumps(call["arguments"]))
        result = count_stock(**call["arguments"])  # ④ our code runs it
        messages.append({"role": "tool", "tool_call_id": call["id"],
                         "content": str(result)})
    final = complete(messages, tools=[STOCK_TOOL], model=model,
                     feature="ch01-tool")  # ⑤ the result goes back
    return final["text"]
# endregion


if __name__ == "__main__":
    # region: two-questions
    print("answer:", ask("How many lavender plants do you have in stock?"))
    print("answer:", ask("In one sentence: why does lavender like sun?"))
    # endregion
