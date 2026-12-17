"""Exercise 1.2: a second function, price_of, and code that runs whichever one the model names.
Book: Chapter 1, section 1.10
Run: python -m solutions.ch01_ex2
"""
from host.gateway import complete
from host.stand_in import FakeModel

STOCK = {"lavender": 14, "rosemary": 0, "fern": 6}
PRICES = {"lavender": 4.5, "fern": 7.0}  # made-up prices in US dollars


def count_stock(plant: str) -> int:
    return STOCK.get(plant.lower(), 0)


def price_of(plant: str) -> float:
    return PRICES.get(plant.lower(), 0.0)


FUNCTIONS = {"count_stock": count_stock, "price_of": price_of}


def tool(name: str, description: str) -> dict:
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "required": ["plant"],
                       "properties": {"plant": {"type": "string"}}}}}


TOOLS = [tool("count_stock", "Count how many plants of one kind are in stock."),
         tool("price_of", "The price in US dollars of one plant of one kind.")]
model = FakeModel([{"tool_calls": [{"id": "call_1", "name": "price_of",
                                     "arguments": {"plant": "fern"}}]}])
reply = complete([{"role": "user", "content": "What does a fern cost?"}],
                 tools=TOOLS, model=model, feature="ch01-ex2")
for call in reply["tool_calls"]:
    result = FUNCTIONS[call["name"]](**call["arguments"])
    print("ran", call["name"], "->", result)
