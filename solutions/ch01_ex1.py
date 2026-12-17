"""Exercise 1.1: a narrower tool description, and the same lavender question again.
Book: Chapter 1, section 1.10
Run: python -m solutions.ch01_ex1
"""
import copy

from ch01 import first_tool

narrow = copy.deepcopy(first_tool.STOCK_TOOL)
narrow["function"]["description"] = (
    "Count seed packets of one kind in stock. Never use it for live plants.")
first_tool.STOCK_TOOL = narrow  # ask() reads the module's STOCK_TOOL when it runs
print("answer:", first_tool.ask("How many lavender plants do you have in stock?"))
