"""Talks to an MCP server by hand: one JSON-RPC message per line, no client library.
Book: Chapter 2, section 2.5
Run: python -m ch02.talk_raw first-try
"""
import json
import subprocess
import sys

# region: envelope
ENVELOPE = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",  # ① required
    "io.modelcontextprotocol/clientCapabilities": {},  # ② required
    "io.modelcontextprotocol/clientInfo": {"name": "talk_raw", "version": "0.1"},
}


def request(number: int, method: str, params: dict,
            envelope: dict | None) -> dict:
    """One JSON-RPC request; an envelope, if any, goes into params._meta."""
    if envelope is not None:
        params = {**params, "_meta": envelope}  # ③
    return {"jsonrpc": "2.0", "id": number, "method": method, "params": params}
# endregion


# region: talk
def talk(messages: list[tuple[str, dict, dict | None]], server: str) -> None:
    """Start the server as a child process and send it one line per message."""
    child = subprocess.Popen([sys.executable, "-m", server], text=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE)  # ①
    for number, (method, params, envelope) in enumerate(messages, start=1):
        line = json.dumps(request(number, method, params, envelope))
        print(">>>", line)
        child.stdin.write(line + "\n")  # ② one message, one line
        child.stdin.flush()
        print("<<<", child.stdout.readline().strip())  # ③ read one line back
    child.stdin.close()  # ④ end of input: the server stops
    for rest in child.stdout:  # ⑤ whatever it still wrote
        print("<<<", rest.strip())
    child.wait(timeout=5)
# endregion


# region: orders
SEARCH = {"name": "search_plants", "arguments": {"query": "lav"}}
ORDERS = {
    "first-try": [("server/discover", {}, None), ("tools/list", {}, None)],
    "envelope": [("server/discover", {}, ENVELOPE), ("tools/list", {}, ENVELOPE),
                 ("tools/call", SEARCH, ENVELOPE), ("tools/list", {}, None)],
    "too-late": [("tools/list", {}, None), ("server/discover", {}, ENVELOPE)],
}
# endregion

if __name__ == "__main__":
    server = sys.argv[3] if sys.argv[2:3] == ["--server"] else "ch02.server"
    talk(ORDERS[sys.argv[1]], server)
