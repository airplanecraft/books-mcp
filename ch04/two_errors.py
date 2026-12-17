"""Sends bad tools/call requests by hand and prints the replies and the server's log: two kinds of error.
Book: Chapter 4, section 4.4
Run: python -m ch04.two_errors
"""
import json
import subprocess
import sys


# region: bad-calls
ENVELOPE = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
            "io.modelcontextprotocol/clientCapabilities": {}}  # chapter 2
BAD_CALLS = [
    {"arguments": {"sku": "LAV-HID"}},  # ① no tool name at all
    {"name": "cancel_order", "arguments": {"order_id": "O-1003"}},  # ②
    {"name": "get_stock", "arguments": {}},  # ③ sku is missing
    {"name": "reserve_item", "arguments": {"sku": "LAV-HID", "quantity": 5,
     "store": "Millbeck", "customer": "Ada Ashdown"}},  # ④ too many
    {"name": "get_stock", "arguments": {"sku": "NOPE"}},  # ⑤ unknown SKU
]
# endregion


# region: send
def send(server: str, calls: list[dict]) -> None:
    """One server process; each call as tools/call with the envelope."""
    child = subprocess.Popen([sys.executable, "-m", server], text=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE)
    for number, params in enumerate(calls, start=1):
        message = {"jsonrpc": "2.0", "id": number, "method": "tools/call",
                   "params": {**params, "_meta": ENVELOPE}}
        line = json.dumps(message)
        child.stdin.write(line + "\n")
        child.stdin.flush()
        print(">>>", json.dumps(params))  # the envelope is left out here
        reply = json.loads(child.stdout.readline())
        reply.get("result", {}).pop("_meta", None)  # serverInfo left out here
        print("<<<", json.dumps(reply))
    child.stdin.close()
    for log in child.stderr:  # the server's own log, on stderr
        if log.startswith(("Tool ", "ValueError")):
            print("log:", log.strip())
    child.wait(timeout=5)
# endregion


if __name__ == "__main__":
    send("brackenfold.server", BAD_CALLS)
    print("--- the naive server ch04/value_error.py, same unknown SKU")
    send("ch04.value_error", BAD_CALLS[-1:])
