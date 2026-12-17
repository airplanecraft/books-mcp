"""The host's tool box: the tools of one or more MCP servers, under the names the model sees.
Book: Chapter 6, section 6.1
Run: python -m ch06.ask
"""
import sys
from contextlib import AsyncExitStack

from mcp import Client, StdioServerParameters
from mcp.types import Tool

from host.adapter import result_text, to_model_tool


def stdio(module: str) -> StdioServerParameters | str:
    """A server of this repository, started as `python -m module`; a URL goes to Client as it is."""
    if module.startswith("http"):  # chapter 9: a server already running over HTTP
        return module
    return StdioServerParameters(command=sys.executable, args=["-m", module])


# region: list-all-tools
async def list_all_tools(client: Client) -> list[Tool]:
    """Every tool, page by page, until there is no next cursor."""
    tools, cursor = [], None
    while True:
        page = await client.list_tools(cursor=cursor)
        tools += page.tools
        cursor = page.next_cursor
        if not cursor:
            return tools
# endregion


# region: toolbox
class Toolbox:
    """Model tool name -> (client, MCP tool name), plus the model's list."""

    def __init__(self, separator: str = "__") -> None:
        self.separator = separator
        self.routes: dict[str, tuple[Client, Tool]] = {}
        self.model_tools: list[dict] = []
        self.owners: dict[str, str] = {}
        self.clients: dict[str, Client] = {}  # server name -> its client

    async def add(self, server: str, client: Client,
                  prefix: bool = True) -> None:
        additions = {}
        for tool in await list_all_tools(client):
            name = server + self.separator + tool.name if prefix else tool.name
            if name in self.routes or name in additions:  # ① ambiguous route
                owner = self.owners.get(name, server)
                raise ValueError(
                    f"tool {name!r} listed by {owner!r} and {server!r}")
            additions[name] = tool
        self.clients[server] = client
        for name, tool in additions.items():
            self.owners[name] = server
            self.routes[name] = (client, tool)
            self.model_tools.append(to_model_tool(tool, name))

    async def call(self, name: str, arguments: dict) -> str:
        if name not in self.routes:  # ② a name the model made up
            return f"There is no tool called {name!r}."
        client, tool = self.routes[name]
        result = await client.call_tool(tool.name, arguments)  # ③ MCP name
        return result_text(result)
# endregion


# region: open-toolbox
async def open_toolbox(stack: AsyncExitStack, servers: dict[str, str],
                       separator: str = "__") -> Toolbox:
    """Start each server and collect its tools; two or more get prefixes."""
    toolbox = Toolbox(separator)
    for server, module in servers.items():
        client = await stack.enter_async_context(Client(stdio(module)))
        await toolbox.add(server, client,
                          prefix=len(servers) > 1 and bool(separator))
    return toolbox
# endregion


def first_error(error: BaseException) -> BaseException:
    """The error inside the groups that the client's task groups wrap it in."""
    while isinstance(error, BaseExceptionGroup):
        error = error.exceptions[0]
    return error
