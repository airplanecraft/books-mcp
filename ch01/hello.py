"""Hello, gateway: one plain question to the model, then the tokens and the cost of that call.
Book: Chapter 1, section 1.4
Run: python -m ch01.hello
"""
from host.gateway import complete

# region: hello
question = "In one sentence: what does a garden shop sell?"
reply = complete([{"role": "user", "content": question}],
                 feature="ch01-hello")
print("text:", reply["text"])
print("tokens in/out:", reply["usage"]["in"], reply["usage"]["out"])
print(f"cost: US${reply['usd']:.6f} (upper bound)")
# endregion
