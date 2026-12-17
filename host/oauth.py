"""The host signs in: OAuthClientProvider with a pre-registered client, and a tool box that reports refusals.
Book: Chapter 10, section 10.5
Run: python -m ch10.host sam 3
"""
import asyncio
from collections.abc import Callable
from contextlib import AsyncExitStack

import httpx2
from mcp import Client, MCPError
from mcp.client.auth import AuthorizationCodeResult, OAuthClientProvider
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata, OAuthToken

from host.servers import Toolbox

CLIENT_ID = "brackenfold-host"  # registered with the issuer beforehand
REDIRECT = "http://127.0.0.1:8799/callback"  # registered too; nobody listens there


# region: provider
class Storage:
    """TokenStorage: the client's ID is here before the first request."""

    def __init__(self) -> None:
        self.tokens: OAuthToken | None = None
        self.client = OAuthClientInformationFull(  # ① pre-registered
            client_id=CLIENT_ID, redirect_uris=[REDIRECT],
            token_endpoint_auth_method="none")

    async def get_tokens(self) -> OAuthToken | None:
        return self.tokens

    async def set_tokens(self, tokens: OAuthToken) -> None:
        print(f"host: new token, scope {tokens.scope!r}", flush=True)
        self.tokens = tokens

    async def get_client_info(self) -> OAuthClientInformationFull:
        return self.client

    async def set_client_info(self, info: OAuthClientInformationFull) -> None:
        raise RuntimeError("the provider tried to register a new client")


def provider(url: str, sign_in: Callable[[str], AuthorizationCodeResult]
             ) -> OAuthClientProvider:
    """Discovery, PKCE, state, iss, the token, step-up: all the SDK's."""
    waiting: list[AuthorizationCodeResult] = []

    async def open_browser(authorization_url: str) -> None:  # ② a person
        waiting.append(await asyncio.to_thread(sign_in, authorization_url))

    async def come_back() -> AuthorizationCodeResult:  # ③ the redirect
        return waiting.pop()

    return OAuthClientProvider(
        server_url=url, storage=Storage(), client_metadata=OAuthClientMetadata(
            redirect_uris=[REDIRECT], token_endpoint_auth_method="none"),
        redirect_handler=open_browser, callback_handler=come_back)
# endregion


class SignedInToolbox(Toolbox):
    """Chapter 6's tool box; a refused call becomes a message the model can read."""

    refusal = ""

    async def note(self, response: httpx2.Response) -> None:  # an httpx2 response hook
        if response.status_code == 403:  # the SDK's client keeps only "error response"
            self.refusal = response.headers.get("www-authenticate", "")

    async def call(self, name: str, arguments: dict) -> str:
        try:
            return await super().call(name, arguments)
        except MCPError as error:
            return f"The server refused: {error.error.message}. {self.refusal}"


async def open_signed_in(stack: AsyncExitStack, url: str, sign_in: Callable,
                         show: Callable | None = None) -> SignedInToolbox:
    """Connect to one protected server as the person sign_in stands for."""
    toolbox = SignedInToolbox()
    hooks = {"response": [toolbox.note] + ([show] if show else [])}
    http = httpx2.AsyncClient(auth=provider(url, sign_in), event_hooks=hooks)
    await stack.enter_async_context(http)
    client = Client(streamable_http_client(url, http_client=http))
    await toolbox.add("brackenfold", await stack.enter_async_context(client), prefix=False)
    return toolbox
