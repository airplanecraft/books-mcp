"""Our host and the model ask the protected shop for a staff task, signed in as alice or sam.
Book: Chapter 10, section 10.5
Run: python -m ch10.host sam 3
"""
# Start the issuer and the server first (sh ch10/probe.sh sam does both and prints their logs).
# With one run it prints every HTTP request the host makes: discovery, sign-in, step-up.
import asyncio
import sys
from contextlib import AsyncExitStack
from urllib.parse import parse_qsl

from authserver.person import sign_in
from host.context import first_messages
from host.loop import print_step, run_loop
from host.oauth import open_signed_in

URL = "http://127.0.0.1:8765/mcp"
SYSTEM = ("You help the staff and customers of Brackenfold Garden Supply, a garden shop with two"
          " stores, Harlow Road and Millbeck. Use the tools; do not guess. Keep answers short.")
TASK = "A delivery came in: set the stock of Rosemary at Harlow Road to 24."


async def show(response) -> None:  # each HTTP request the host makes, and its answer
    sent = response.request  # for /token, the form's field names; never the values
    form = sorted(dict(parse_qsl(sent.content.decode()))) if sent.url.path == "/token" else []
    print(sent.method, f"{sent.url.host}:{sent.url.port}{sent.url.path}", sent.headers.get("mcp-method", "-"),
          *form, "->", response.status_code, response.headers.get("www-authenticate", ""))


# region: sign-in
async def ask(person: str, runs: int) -> None:
    """The staff task through the model, signed in as person, runs times."""
    for run in range(1, runs + 1):
        async with AsyncExitStack() as stack:
            toolbox = await open_signed_in(  # ① a script plays the person
                stack, URL, lambda url: sign_in(url, person),
                show=show if runs == 1 else None)  # ② the round trip
            client = toolbox.clients["brackenfold"]
            system = f"{SYSTEM} The person signed in is {person}."  # ③
            messages = await first_messages(client, system, TASK)
            done = await run_loop(messages, toolbox, feature="ch10-ask",
                                  show=print_step if run == 1 else None)
            print(f"{person} run {run}: model calls {done['steps']},",
                  f"answer: {done['answer']}")
# endregion


if __name__ == "__main__":
    asyncio.run(ask(sys.argv[1], int(sys.argv[2])))
