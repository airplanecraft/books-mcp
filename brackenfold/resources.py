"""The shop's care notes as resources: thirty written notes, and a template for any plant in the catalogue.
Book: Chapter 5, section 5.2
Run: python -m ch05.read_care
"""
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError
from mcp.server.mcpserver.resources import TextResource

from brackenfold.store import connect

CARE = Path(__file__).resolve().parent / "data" / "care"


# region: care-notes
def care_uri(sku: str) -> str:
    return f"brackenfold://plants/{sku}/care"


def register_notes(mcp: MCPServer) -> None:
    """One fixed resource for each written note in data/care/."""
    for path in sorted(CARE.glob("*.md")):
        sku = path.stem
        text = path.read_text(encoding="utf-8")
        title = text.splitlines()[0].removeprefix("# ")
        mcp.add_resource(TextResource(
            uri=care_uri(sku),  # ① the resource's identity
            name=f"{sku} care",
            title=f"Care notes: {title}",
            mime_type="text/markdown",
            text=text))  # ② read once, at start
# endregion


# region: care-template
CARE_TEMPLATE = "brackenfold://plants/{sku}/care"
NO_NOTE = """# {name} ({sku})

Fictional care notes, not horticultural advice.

- Sun: {sun}.
- No written care note yet; ask in store.
"""


def care_note(sku: str) -> str:
    """A short note for a catalogue plant without a written one."""
    with connect() as db:
        plant = db.execute("SELECT * FROM plants WHERE sku = ?",
                           (sku,)).fetchone()  # ③ check before use
    if plant is None:
        raise ResourceNotFoundError(f"No plant with SKU {sku!r}")  # ④
    return NO_NOTE.format(**plant)  # ⑤ fixed resources are tried first
# endregion


# region: register-resources
def register(mcp: MCPServer) -> None:
    """Put the care notes and their template on the server."""
    register_notes(mcp)
    mcp.resource(CARE_TEMPLATE, name="care",
                 title="Care notes for one plant",
                 mime_type="text/markdown")(care_note)  # ⑥
# endregion
