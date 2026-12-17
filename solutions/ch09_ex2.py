"""Exercise 9.2: the shop's server over HTTP, with one more allowed web origin, http://shop.example.
Book: Chapter 9, section 9.11
Run: python -m solutions.ch09_ex2
"""
from mcp.server.transport_security import TransportSecuritySettings

from brackenfold import server

LOOPBACK = ["127.0.0.1:*", "localhost:*", "[::1]:*"]  # the SDK's own list
SECURITY = TransportSecuritySettings(allowed_hosts=LOOPBACK,  # replaces the automatic settings
                                     allowed_origins=[f"http://{host}" for host in LOOPBACK] + ["http://shop.example"])

if __name__ == "__main__":
    server.build().run("streamable-http", host="127.0.0.1", port=8765,
                       transport_security=SECURITY)
