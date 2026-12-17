"""What a host does with prompts and resources: it turns them into messages for the model.
Book: Chapter 6, section 6.5
Run: python -m ch06.ask --prompt
"""
from mcp import Client


# region: prompt-messages
async def prompt_messages(client: Client, name: str,
                          arguments: dict[str, str]) -> list[dict]:
    """A prompt the user picked, as messages for the model."""
    got = await client.get_prompt(name, arguments)
    return [{"role": message.role, "content": message.content.text}
            for message in got.messages]
# endregion


# region: attach-resource
async def attach_resource(client: Client, uri: str) -> dict:
    """A resource the host chose, as a message the model reads first."""
    got = await client.read_resource(uri)
    text = "\n".join(part.text for part in got.contents)
    return {"role": "user", "content": f"(attached by the app: {uri})\n{text}"}
# endregion


# region: first-messages
async def first_messages(client: Client, system: str, question: str,
                         prompt: tuple | None = None,
                         attach: str = "") -> list[dict]:
    """System message, an attached resource if any, then the user's turn."""
    messages = [{"role": "system", "content": system}]
    if attach:  # ① the host decided to attach it
        messages.append(await attach_resource(client, attach))
    if prompt:  # ② the user picked a prompt instead of typing
        return messages + await prompt_messages(client, *prompt)
    return messages + [{"role": "user", "content": question}]
# endregion
