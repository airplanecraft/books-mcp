"""Human in the loop at the host: a person says yes or no before any tool that is not on the allow list.
Book: Chapter 7, section 7.1
Run: python -m ch07.ask --answers ch07/answers.txt
"""
import json
from contextlib import AsyncExitStack

from mcp import Client

from host.elicit_ui import Ask, terminal_form
from host.servers import Toolbox, stdio


# region: ask-first
class AskFirst(Toolbox):
    """A tool box that asks a person before every tool not on its allow list."""

    def __init__(self, ask: Ask, allow: set[str], separator: str = "__"):
        super().__init__(separator)
        self.ask, self.allow = ask, allow

    async def call(self, name: str, arguments: dict) -> str:
        if name in self.routes and name not in self.allow:  # ① the host's list
            shown = json.dumps(arguments, ensure_ascii=False)
            if self.ask(f"Run {name} {shown}? [y/n] ").strip() != "y":
                return "The person said no; the tool did not run."  # ②
        return await super().call(name, arguments)
# endregion


# region: open-asking-toolbox
async def open_asking_toolbox(stack: AsyncExitStack, servers: dict[str, str],
                              ask: Ask, allow: set[str]) -> AskFirst:
    """Like open_toolbox(), plus a form for each server's questions."""
    toolbox = AskFirst(ask, allow)
    for server, module in servers.items():
        client = await stack.enter_async_context(Client(
            stdio(module), elicitation_callback=terminal_form(server, ask)))  # ③
        await toolbox.add(server, client, prefix=len(servers) > 1)
    return toolbox
# endregion
