"""The host's side of elicitation: a form in the terminal, answered by a person or from a file.
Book: Chapter 7, section 7.2
Run: python -m ch07.ask --answers ch07/answers.txt
"""
from collections.abc import Callable
from pathlib import Path

from mcp.types import ElicitRequestParams, ElicitResult

Ask = Callable[[str], str]  # shows a prompt, returns what the person typed


# region: terminal-form
def terminal_form(server: str, ask: Ask) -> Callable:
    """An elicitation callback that puts the server's form in the terminal."""
    async def callback(context, params: ElicitRequestParams) -> ElicitResult:
        print(f"[{server}] asks: {params.message}")  # ① which server asks
        if params.mode == "url":  # ② this host shows forms only
            return ElicitResult(action="decline")
        action = ask("  accept, decline or cancel? ").strip()
        if action != "accept":
            return ElicitResult(action="decline" if action == "decline"
                                else "cancel")
        content = {}
        for name, field in params.requested_schema["properties"].items():
            kind = field.get("format", field["type"])  # ③ one line per field
            text = ask(f"  {field.get('title', name)} ({kind}): ").strip()
            content[name] = {"integer": int, "number": float,
                             "boolean": lambda t: t == "yes"}.get(
                                 field["type"], str)(text)
        return ElicitResult(action="accept", content=content)
    return callback
# endregion


def from_file(path: str) -> Ask:
    """Answers fed from a file, one per line, printed so the run shows them."""
    lines = iter(Path(path).read_text(encoding="utf-8").splitlines())

    def ask(prompt: str) -> str:
        answer = next(lines)
        print(prompt + answer)
        return answer
    return ask
