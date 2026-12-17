"""The shop's server as an OAuth resource server: it checks every token and guards its tools.
Book: Chapter 10, section 10.2
Run: python -m brackenfold.auth
"""
# Start the demo issuer first, in another terminal: uv run python -m authserver.issuer
import jwt
import uvicorn
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from starlette.applications import Starlette
from starlette.middleware import Middleware

from brackenfold import server
from brackenfold.scopes import ToolScopes

ISSUER = "http://127.0.0.1:8790"  # the demo issuer in authserver/
URL = "http://127.0.0.1:8765/mcp"  # this server, the audience of its tokens
METADATA = "http://127.0.0.1:8765/.well-known/oauth-protected-resource/mcp"


# region: verifier
class JwtVerifier:
    """A TokenVerifier: signature, issuer, audience and expiry of a JWT."""

    def __init__(self, issuer: str, audience: str):
        self.issuer, self.audience = issuer, audience
        self.keys = jwt.PyJWKClient(f"{issuer}/jwks")  # ① public keys

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            key = self.keys.get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, key, algorithms=["RS256"],  # ②
                                issuer=self.issuer, audience=self.audience)
        except jwt.PyJWTError as error:  # ③ any failure: no token at all
            print(f"token rejected: {type(error).__name__}: {error}", flush=True)
            return None
        return AccessToken(  # ④ what the SDK and the tools see
            token=token, client_id=claims["client_id"], subject=claims["sub"],
            scopes=claims["scope"].split(), expires_at=claims["exp"],
            resource=claims["aud"], claims=claims)
# endregion


# region: protect
def protected_app() -> Starlette:
    """The shop's server over HTTP, accepting only the demo issuer's tokens."""
    mcp = server.build(
        token_verifier=JwtVerifier(ISSUER, URL),  # ① check each token
        auth=AuthSettings(issuer_url=ISSUER, resource_server_url=URL,
                          required_scopes=["catalog:read"],  # ② every call
                          validate_token_resource=True))
    app = mcp.streamable_http_app(host="127.0.0.1")  # ③ as run() builds it
    app.user_middleware.append(  # ④ innermost: after the SDK's authentication
        Middleware(ToolScopes, metadata=METADATA))
    return app
# endregion


if __name__ == "__main__":
    uvicorn.run(protected_app(), host="127.0.0.1", port=8765)
