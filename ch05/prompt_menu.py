"""Shows the server's prompts as a menu, as a host would, and gets the seasonal plan with three arguments.
Book: Chapter 5, section 5.5
Run: python -m ch05.prompt_menu
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError

SERVER = StdioServerParameters(command=sys.executable,
                               args=["-m", "brackenfold.server"])
CHOSEN = {"sun": "partial shade", "soil": "clay", "season": "autumn"}


# region: prompt-menu
async def main() -> None:
    async with Client(SERVER) as client:
        listed = await client.list_prompts()  # ① build the menu
        for prompt in listed.prompts:
            names = ", ".join(argument.name
                              for argument in prompt.arguments or [])
            print(f"/{prompt.name}  {prompt.title}  ({names})")
        got = await client.get_prompt("seasonal_plan", CHOSEN)  # ②
        for message in got.messages:
            print(f"[{message.role}] {message.content.text}")
        for arguments in ({**CHOSEN, "soil": "peat"},  # ③ a bad value
                          {"sun": "full sun"}):  # ④ two missing
            try:
                await client.get_prompt("seasonal_plan", arguments)
            except MCPError as error:
                print(f"error {error.error.code}: {error.error.message}")


if __name__ == "__main__":
    asyncio.run(main())
# endregion
