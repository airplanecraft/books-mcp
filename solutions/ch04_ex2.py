"""Exercise 4.2: scores the recorded runs of section 4.7 again with a rule that allows a lookup first, offline.
Book: Chapter 4, section 4.11
Run: python -m solutions.ch04_ex2
"""
import os

os.environ["OFFLINE"] = "1"  # rescoring reads replay/, it never calls the model

from ch04.compare_descriptions import VERSIONS, compare  # noqa: E402

LOOKUPS = {"get_stock": {"search_plants"},  # find the SKU first
           "reserve_item": {"search_plants", "get_stock"},  # check the shelf first
           "none": {"get_order"}}  # read the order, then say no


def lookup_first(expected: str, names: list[str]) -> bool:
    """Right when the first call is the expected tool or a lookup it needs first."""
    if not names:
        return expected == "none"
    return names[0] == expected or names[0] in LOOKUPS.get(expected, set())


if __name__ == "__main__":
    compare(VERSIONS, score=lookup_first)
