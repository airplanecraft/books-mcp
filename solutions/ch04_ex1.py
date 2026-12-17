"""Exercise 4.1: reruns the 16 tasks with version 1, only reserve_item's description changed.
Book: Chapter 4, section 4.11
Run: python -m solutions.ch04_ex1
"""
from pathlib import Path

from ch04.compare_descriptions import compare

EDITED = Path(__file__).resolve().parent / "ch04_ex1.yaml"

if __name__ == "__main__":
    compare({"v1e": EDITED})  # compare its rows with the v1 rows of section 4.7
