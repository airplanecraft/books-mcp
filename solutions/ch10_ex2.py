"""Exercise 10.2: a broader scope covers narrower ones; stock:write also allows what orders:write allows.
Book: Chapter 10, section 10.4
Run: python -m pytest -q tests/test_ch10.py
"""
from brackenfold.scopes import ToolScopes

IMPLIES = {"stock:write": {"orders:write"}}  # a scope -> the narrower scopes it covers


class Hierarchy(ToolScopes):
    """ToolScopes that counts a broader scope as enough for the narrower ones."""

    def allowed(self, needed: str, scopes: list[str]) -> bool:
        return needed in scopes or any(needed in IMPLIES.get(s, ()) for s in scopes)
