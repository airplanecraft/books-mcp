"""Exercise 5.2: the seasonal plan with a fourth argument, how many plants to suggest (optional).
Book: Chapter 5, section 5.10
Run: python -m solutions.ch05_ex2
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.server.mcpserver.prompts.base import UserMessage
from mcp.shared.exceptions import MCPError
from mcp.types import INVALID_PARAMS

from brackenfold.prompts import seasonal_plan
from brackenfold.server import build


def seasonal_plan_sized(sun: str, soil: str, season: str,
                        count: str = "5") -> list[UserMessage]:
    """A season's jobs for one garden bed, for up to count plants."""
    if count not in [str(number) for number in range(1, 11)]:
        raise MCPError(code=INVALID_PARAMS, message="count must be 1 to 10")
    message = seasonal_plan(sun, soil, season)[0]  # checks the other three
    text = message.content.text.replace("up to five", f"up to {count}")
    return [UserMessage(text)]


async def check() -> None:
    server = StdioServerParameters(command=sys.executable,
                               args=["-m", "solutions.ch05_ex2", "--serve"])
    async with Client(server) as client:
        for prompt in (await client.list_prompts()).prompts:
            print(prompt.name, [(argument.name, argument.required)
                               for argument in prompt.arguments])
        got = await client.get_prompt("seasonal_plan", {
            "sun": "full sun", "soil": "sand", "season": "spring", "count": "3"})
        print(got.messages[0].content.text)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        mcp = build()
        mcp.remove_prompt("seasonal_plan")  # swap in the version with count
        mcp.prompt(name="seasonal_plan", title="Seasonal plan for a garden bed")(
            seasonal_plan_sized)
        mcp.run()
    else:
        asyncio.run(check())
