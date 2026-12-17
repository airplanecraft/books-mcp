"""Exercise 2.2: ask for a method the server does not have, with and without the envelope.
Book: Chapter 2, section 2.9
Run: python -m solutions.ch02_ex2
"""
from ch02.talk_raw import ENVELOPE, talk

talk([("tools/delete", {}, ENVELOPE)], "ch02.server")
print("--- a new connection, no envelope")
talk([("tools/delete", {}, None)], "ch02.server")
