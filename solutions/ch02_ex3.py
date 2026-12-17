"""Exercise 2.3: leave one key out of the envelope: first clientCapabilities, then clientInfo.
Book: Chapter 2, section 2.9
Run: python -m solutions.ch02_ex3
"""
from ch02.talk_raw import ENVELOPE, talk

CAPABILITIES = "io.modelcontextprotocol/clientCapabilities"
INFO = "io.modelcontextprotocol/clientInfo"

without_capabilities = {key: value for key, value in ENVELOPE.items()
                        if key != CAPABILITIES}
without_info = {key: value for key, value in ENVELOPE.items() if key != INFO}

talk([("server/discover", {}, without_capabilities)], "ch02.server")
print("--- a new connection")
talk([("tools/list", {}, without_info)], "ch02.server")
