"""Runs the shop's server over Streamable HTTP at http://127.0.0.1:8765/mcp instead of stdio.
Book: Chapter 9, section 9.2
Run: python -m brackenfold.http
"""
import os

from mcp.server.mcpserver import RequestStateSecurity

from brackenfold import orders, server


# region: shared-keys
def state_security() -> RequestStateSecurity | None:
    """One sealing key for every copy of the server, from the environment."""
    secret = os.environ.get("BRACKENFOLD_STATE_SECRET")  # ① 32+ bytes
    if secret:
        return RequestStateSecurity(keys=[secret])  # ② every copy, same key
    return orders.state_security()  # chapter 7: a key of this process only
# endregion


# region: run-http
def main() -> None:
    port = int(os.environ.get("BRACKENFOLD_PORT", "8765"))
    mcp = server.build(security=state_security())
    mcp.run("streamable-http", host="127.0.0.1", port=port)  # ①
# endregion


if __name__ == "__main__":
    main()
