"""Per-tool scopes: middleware that reads the Mcp-Name header and refuses a token without the tool's scope.
Book: Chapter 10, section 10.4
Run: python -m brackenfold.auth
"""
import json

from mcp.server.auth.middleware.bearer_auth import AuthenticatedUser
from starlette.types import ASGIApp, Receive, Scope, Send


# region: tool-scopes
TOOL_SCOPES = {"place_order": "orders:write", "add_to_basket": "orders:write",
               "update_stock": "stock:write"}  # ① other tools: catalog:read


class ToolScopes:
    """Middleware: a layer around the app. It must run after authentication."""

    def __init__(self, app: ASGIApp, metadata: str, table: dict = TOOL_SCOPES):
        self.app, self.metadata, self.table = app, metadata, table

    def allowed(self, needed: str, scopes: list[str]) -> bool:
        return needed in scopes

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        headers = dict(scope.get("headers", []))
        if headers.get(b"mcp-method") == b"tools/call":  # ② mirrored headers
            needed = self.table.get(headers.get(b"mcp-name", b"").decode())
            user = scope.get("user")  # ③ set by the SDK's authentication
            if (needed and isinstance(user, AuthenticatedUser)
                    and not self.allowed(needed, user.scopes)):
                return await self.refuse(send, needed)
        await self.app(scope, receive, send)

    async def refuse(self, send: Send, needed: str) -> None:  # ④ 403
        challenge = (f'Bearer error="insufficient_scope", scope="{needed}", '
                     f'resource_metadata="{self.metadata}"')
        await send({"type": "http.response.start", "status": 403, "headers": [
            (b"content-type", b"application/json"),
            (b"www-authenticate", challenge.encode())]})
        await send({"type": "http.response.body",
                    "body": json.dumps({"error": "insufficient_scope"}).encode()})
# endregion
