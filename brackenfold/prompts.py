"""The seasonal plan as a prompt, and completion of its arguments and of the care template's SKU.
Book: Chapter 5, section 5.5
Run: python -m ch05.prompt_menu
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.prompts.base import UserMessage
from mcp.shared.exceptions import MCPError
from mcp.types import (INVALID_PARAMS, Completion, CompletionArgument,
                       PromptReference, ResourceTemplateReference)

from brackenfold.resources import CARE_TEMPLATE
from brackenfold.store import connect

# region: seasonal-plan
CHOICES = {
    "sun": ["full sun", "partial shade", "full shade"],
    "soil": ["chalk", "clay", "loam", "sand"],
    "season": ["spring", "summer", "autumn", "winter"],
}


def seasonal_plan(sun: str, soil: str, season: str) -> list[UserMessage]:
    """A season's jobs for one garden bed."""
    given = {"sun": sun, "soil": soil, "season": season}
    for name, value in given.items():
        if value not in CHOICES[name]:  # ① say what is allowed
            raise MCPError(code=INVALID_PARAMS,
                           message=f"{name} must be one of {CHOICES[name]}")
    return [UserMessage(  # ② the text the user's model will get
        f"Plan the {season} jobs for a garden bed in {sun} with {soil} "
        f"soil. Use search_plants with sun={sun!r} to find up to five "
        "plants that suit it, and list one job for each plant this "
        "season.")]
# endregion


# region: complete
async def complete(ref: PromptReference | ResourceTemplateReference,
                   argument: CompletionArgument,
                   context: object) -> Completion:
    """Values that fit what the user has typed so far."""
    if isinstance(ref, PromptReference) and ref.name == "seasonal_plan":
        choices = CHOICES.get(argument.name, [])
    elif (isinstance(ref, ResourceTemplateReference)
          and ref.uri == CARE_TEMPLATE and argument.name == "sku"):
        with connect() as db:
            rows = db.execute("SELECT sku FROM plants ORDER BY sku")
            choices = [row["sku"] for row in rows]
    else:  # ③ a name the server does not have
        raise MCPError(code=INVALID_PARAMS, message="Nothing to complete")
    typed = argument.value.lower()
    found = [choice for choice in choices  # ④ any word may match
             if any(word.startswith(typed)
                    for word in choice.lower().split())]
    return Completion(values=found[:100], total=len(found),
                      hasMore=len(found) > 100)
# endregion


# region: register-prompts
def register(mcp: MCPServer) -> None:
    """Put the prompt and the completion handler on the server."""
    mcp.prompt(title="Seasonal plan for a garden bed")(seasonal_plan)
    mcp.completion()(complete)  # ⑤ one handler for the whole server
# endregion

