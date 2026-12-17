"""search_plants again, now with a link to each plant's care notes after its data.
Book: Chapter 5, section 5.4
Run: python -m ch05.links
"""
import json
from typing import Annotated

from mcp.server import MCPServer
from mcp.types import CallToolResult, ResourceLink, TextContent

from brackenfold import tools
from brackenfold.resources import care_uri
from brackenfold.tools import READ_ONLY, Plant, Sun


# region: search-with-links
def search_plants(query: str = "", sun: Sun | None = None, limit: int = 5
                  ) -> Annotated[CallToolResult, list[Plant]]:  # ①
    """The same search as chapter 4, with a resource link per plant."""
    plants = tools.search_plants(query, sun, limit)
    blocks: list[TextContent | ResourceLink] = []
    for plant in plants:
        blocks.append(TextContent(type="text",
                                  text=json.dumps(plant, indent=2)))
        blocks.append(ResourceLink(  # ② a pointer, not the text
            type="resource_link", uri=care_uri(plant["sku"]),
            name=f"{plant['sku']} care", mimeType="text/markdown"))
    return CallToolResult(content=blocks,
                          structured_content={"result": plants})  # ③
# endregion


# region: register-links
def register(mcp: MCPServer, descriptions: dict[str, str]) -> None:
    """Put search_plants with links on the server."""
    mcp.add_tool(search_plants, description=descriptions["search_plants"],
                 annotations=READ_ONLY)
# endregion
