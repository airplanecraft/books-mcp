"""A tiny server written with the SDK's low-level API that lists its five resources two at a time.
Book: Chapter 5, section 5.7
Run: python -m ch05.pages
"""
# region: paged-server
import anyio
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.types import ListResourcesResult, PaginatedRequestParams, Resource

NOTES = [Resource(uri=f"demo://note/{number}", name=f"note {number}")
         for number in range(1, 6)]
PAGE = 2  # a page size chosen for this demo


async def list_resources(context: object, params: PaginatedRequestParams | None
                         ) -> ListResourcesResult:
    start = int(params.cursor) if params and params.cursor else 0  # ①
    end = start + PAGE
    more = str(end) if end < len(NOTES) else None  # ② no cursor: the end
    return ListResourcesResult(resources=NOTES[start:end], next_cursor=more)


async def main() -> None:
    server = Server("paged", on_list_resources=list_resources)
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    anyio.run(main)
# endregion
